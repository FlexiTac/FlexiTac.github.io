"""Pictures and the clip for the World models page: one real episode, and what 3D World Simulator's released model predicts.

    python world_figs.py CHECKPOINT_DIR EPISODE WORK_DIR [PACKAGES_DIR]
    python world_figs.py trial VIDEO          the picture of the trial run, from the out/trial.mp4 its last step makes

CHECKPOINT_DIR  checkpoints/assembly/ of huggingface.co/datasets/jwang771/3d-world-simulator: vae.pth and dynamics.pth
                (loaded with weights_only=True) and seed_episode_10.h5, which holds the episode's latents and actions
EPISODE         data/processed/assembly/packed/episode_10.hdf5 of the same dataset: camera images, depth and touch
WORK_DIR        a folder for the clip's frames
PACKAGES_DIR    optional folder with PyAV, if the Python environment lacks it

Needs PyTorch with an NVIDIA GPU (about 6 GB), h5py, PyAV, OpenCV, matplotlib, Pillow and the ffmpeg program. The networks
are written from jwang771/3d-world-simulator at e17a08a. The dynamics model loads with strict=True, and the decoder has to
use every weight of the released one, so both are the same networks. Gaussians are drawn by a small renderer in PyTorch
instead of gsplat, with the display filters of the project's WorldModel.decode.

Writes doc/assets/img/world-*.webp and doc/assets/video/world-models.mp4 and updates their version tags in world-models.md.
The page's figure (il_arch_svg.py, world()) uses scene, tips, grid, next, view and feel, so run that script afterwards.

The released model was trained on this episode, and the page says so. Its last real input is frame 12: the figure shows the
step from there to frame 13, the clip everything after it, with the model's own predictions fed back in.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

if len(sys.argv) > 4:
    sys.path.insert(0, sys.argv[4])
import cv2
import h5py
import matplotlib
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont

DOC = Path(__file__).resolve().parents[2]
IMG, VIDEO, PAGE = DOC / "assets/img", DOC / "assets/video/world-models.mp4", DOC / "_src/pages/robot-learning/world-models.md"
VIRIDIS = matplotlib.colormaps["viridis"]
FIRST, HISTORY = 5, 8                       # the episode's start frame in task.json, and how many real latents the model gets
NOW = FIRST + HISTORY - 1                   # the last real one
LO, HI = np.array([-.34, -.095, -.085]), np.array([.24, .12, .295])     # the task's workspace in metres
gpu = lambda a: torch.as_tensor(np.asarray(a, np.float32), device="cuda")
# the checkpoints also hold plain NumPy arrays; weights_only=True refuses anything beyond these types
torch.serialization.add_safe_globals([np.ndarray, np.dtype, np._core.multiarray._reconstruct, np._core.multiarray.scalar]
                                     + [type(np.dtype(t)) for t in ("float32", "float64", "int64")])


# --- the dynamics model ---------------------------------------------------------------------------------------------------

class Conv2(nn.Sequential):
    def __init__(self, a, b):
        super().__init__(nn.Conv3d(a, b, 3, padding=1), nn.GroupNorm(4, b), nn.SiLU(), nn.Conv3d(b, b, 3, padding=1), nn.GroupNorm(4, b), nn.SiLU())

    def forward(self, x, film=None):
        if film is None:
            return super().forward(x)
        gain, shift = (v[:, :, None, None, None] for v in film)
        n = gain.shape[1] // 2
        x = self[2](self[1](self[0](x)) * (1 + gain[:, :n]) + shift[:, :n])
        return self[5](self[4](self[3](x)) * (1 + gain[:, n:]) + shift[:, n:])


def mlp(i, h, o):
    return nn.Sequential(nn.Linear(i, h), nn.SiLU(), nn.Linear(h, o))


class Temporal(nn.Module):
    """Attention over the moments, each one only to itself and earlier ones."""
    def __init__(self, c, heads=4):
        super().__init__()
        self.h, self.norm, self.qkv, self.proj, self.norm2 = heads, nn.LayerNorm(c), nn.Linear(c, 3 * c), nn.Linear(c, c), nn.LayerNorm(c)
        self.ff = nn.Sequential(nn.Linear(c, 2 * c), nn.GELU(), nn.Linear(2 * c, c))

    def forward(self, x):
        b, t, c = x.shape
        q, k, v = self.qkv(self.norm(x)).view(b, t, 3, self.h, c // self.h).permute(2, 0, 3, 1, 4)
        x = x + self.proj(F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).reshape(b, t, c))
        return x + self.ff(self.norm2(x))


class Dynamics(nn.Module):
    """z: 8 latents and one slot of noise, (B, 9, 8, nz, ny, nx); a: their 9 actions; n: the noise level of each slot."""
    def __init__(self, w=56, A=14, e=128, levels=3):
        super().__init__()
        c, self.levels = 4 * w, levels
        ws, fin = [min(w * 2 ** i, c) for i in range(levels)], 8 + 8 + 1
        self.action_ch = mlp(A, e, 8)
        for i, wi in enumerate(ws):
            setattr(self, f"enc{i}", Conv2((HISTORY + 1) * fin if i == 0 else ws[i - 1], wi))
        self.mid, self.lat, self.pose, self.noise = Conv2(ws[-1], c), nn.Conv3d(fin, c, 1), mlp(A + 1, e, c), mlp(1, e, c)
        self.slot_embed, self.temporal, prev = nn.Parameter(torch.zeros(HISTORY + 1, c)), nn.Sequential(Temporal(c), Temporal(c)), c
        for i in reversed(range(levels)):
            setattr(self, f"dec{i}", Conv2(prev + ws[i], ws[i]))
            prev = ws[i]
        self.out, self.film_tok = nn.Conv3d(w, 8, 1), mlp(A + 2, e, 2 * c)
        self.film_dec = nn.ModuleList([mlp(A + 1, e, 4 * wi) for wi in ws])

    def forward(self, z, a, n):
        b, t, _, *grid = z.shape
        n, wide = n[..., None], lambda v: v[..., None, None, None]
        f = torch.cat([z, wide(torch.cat([self.action_ch(a), n], -1)).expand(-1, -1, -1, *grid)], 2)
        x, skips = f.flatten(1, 2), []
        for i in range(self.levels):
            x = getattr(self, f"enc{i}")(x if i == 0 else F.avg_pool3d(x, 2))
            skips.append(x)
        x = self.mid(F.avg_pool3d(x, 2))
        c, coarse = x.shape[1], x.shape[-3:]
        when = (torch.arange(t, device=z.device, dtype=z.dtype) - (t - 2))[None, :, None].expand(b, -1, 1) / 10
        token = self.pose(torch.cat([a, when], -1)) + self.noise(n) + self.slot_embed[None]
        low = self.lat(F.adaptive_avg_pool3d(f.flatten(0, 1), coarse)).view(b, t, c, *coarse)
        gain, shift = self.film_tok(torch.cat([a, when, n], -1)).chunk(2, -1)
        k = (low + x[:, None]) * (1 + wide(gain)) + wide(shift) + wide(token)
        k = self.temporal(k.permute(0, 3, 4, 5, 1, 2).reshape(-1, t, c)).view(b, *coarse, t, c)[..., -1, :].permute(0, 4, 1, 2, 3)
        q = torch.cat([a[:, -1], n[:, -1]], -1)
        for i in reversed(range(self.levels)):
            up = F.interpolate(k, size=skips[i].shape[-3:], mode="trilinear", align_corners=False)
            k = getattr(self, f"dec{i}")(torch.cat([up, skips[i]], 1), self.film_dec[i](q).chunk(2, -1))
        return self.out(k)


def read_latents(f):
    """Only the cells that differ from the frame's empty cell are stored."""
    c, *grid = (int(v) for v in f.attrs["z_shape"])
    at, out = f["z_off"][:], []
    for t, (empty, bits) in enumerate(zip(f["z_bg"][:], f["z_mask"][:])):
        z = np.repeat(empty[:, None], np.prod(grid), 1)
        z[:, np.unpackbits(bits)[:z.shape[1]].astype(bool)] = f["z_vals"][at[t]:at[t + 1]].T
        out.append(z.reshape(c, *grid))
    return np.stack(out).astype(np.float32)


@torch.no_grad()
def predict(path, z, actions):
    """Eight real latents, then only the recorded actions: each prediction is the next step's input."""
    ck = torch.load(path, map_location="cpu", weights_only=True)
    net = Dynamics().cuda().eval()
    net.load_state_dict(ck["model_state_dict"], strict=True)
    a = (gpu(actions) - gpu(ck["action_mean"])) / gpu(ck["action_std"])
    past, level, out = gpu(z[FIRST:NOW + 1])[None], gpu([[ck["args"]["infer_hist_noise"]] * HISTORY + [1.]]), []
    torch.manual_seed(0)
    for t in range(NOW + 1, len(z)):
        nxt = net(torch.cat([past, torch.randn_like(past[:, :1])], 1), a[t - HISTORY:t + 1][None], level)
        out.append(nxt[0].cpu())
        past = torch.cat([past[:, 1:], nxt[None]], 1)
    return out                              # out[0] is frame NOW + 1


# --- the decoder ----------------------------------------------------------------------------------------------------------

OFFSETS = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]


class Decoder:
    def __init__(self, path):
        ck = torch.load(path, map_location="cpu", weights_only=True)
        self.p = {k: v.cuda() for k, v in {**ck["model_state_dict"], **ck["seed_head_state_dict"]}.items()}
        self.used, self.lo, self.hi = set(), self.p["bounds_min_world"], self.p["bounds_max_world"]
        a = ck["args"]
        self.fine = (2 * a["nz"], 2 * a["ny"], 2 * a["nx"])
        self.cell = (self.hi - self.lo) / torch.tensor(self.fine[::-1], device="cuda")

    def w(self, key):
        self.used.add(key)
        return self.p[key]

    def conv(self, x, k):
        w = self.w(k + ".weight")
        return F.conv3d(x, w, self.w(k + ".bias") if k + ".bias" in self.p else None, padding=tuple((v - 1) // 2 for v in w.shape[2:]))

    def norm(self, x, k):
        return F.silu(F.group_norm(x, 8, self.w(k + ".weight"), self.w(k + ".bias")))

    def res(self, x, k):
        return x + self.conv(self.norm(self.conv(self.norm(x, k + ".n1"), k + ".c1"), k + ".n2"), k + ".c2")

    def dense(self, x, k):
        return F.linear(x, self.w(k + ".weight"), self.w(k + ".bias"))

    @torch.no_grad()
    def cells(self, z):
        x, n = gpu(z)[None], "conv_decoder.net"
        for i in (0, 3):
            x = self.norm(self.conv(x, f"{n}.{i}"), f"{n}.{i + 1}")
        x = self.res(self.conv(self.conv(x, n + ".6"), "decoder.level0_conv.0"), "decoder.level0_conv.1")
        coarse = self.conv(x, "decoder.occ_head_0")[0, 0] > 0
        x = F.interpolate(self.conv(x, "decoder.up_1.upsample.0"), scale_factor=2, mode="nearest")
        x = self.res(self.res(x, "decoder.up_1.refine.0"), "decoder.up_1.refine.1")
        y = self.norm(self.conv(x, "decoder.final_z_mix.0"), "decoder.final_z_mix.1")
        scene, robot, thing, pad, press = self.conv(y, "decoder.occ_head_1")[0]
        return dict(coarse=coarse, scene=scene, robot=robot, thing=thing, pad=pad, press=press, feat=x)

    def around(self, v, c):
        v = F.pad(v[0], (1,) * 6)
        return torch.stack([v[:, c[:, 0] + 1 + a, c[:, 1] + 1 + b, c[:, 2] + 1 + d] for a, b, d in OFFSETS]).permute(2, 0, 1).flatten(1)

    def centre(self, c):
        return self.lo + (c.flip(1).float() + .5) * self.cell

    @torch.no_grad()
    def gaussians(self, o):
        """16 Gaussians in every occupied cell, then the display filters: the table layer fades out towards the workspace's edges."""
        occ, thing, robot = o["scene"] > 0, o["thing"] > 0, o["robot"] > 0
        near = F.max_pool3d(thing.float()[None, None], 3, 1, 1)[0, 0] > .5
        kinds = [m.nonzero() for m in (near & occ, robot & occ, occ & ~thing & ~robot)]
        c, table, rows = torch.cat(kinds), torch.cat([torch.full((len(k),), i == 2, device="cuda") for i, k in enumerate(kinds)]), []
        for part in c.split(20000):
            x = F.layer_norm(self.around(o["feat"], part), (1728,), self.w("head.in_norm.weight"), self.w("head.in_norm.bias"))
            for i in (0, 2, 4):
                x = F.silu(self.dense(x, f"head.net.{i}"))
            rows.append(self.dense(x, "head.net.6").view(-1, 16, 14))
        r, base = torch.cat(rows), float(np.log(.0015))
        xyz = (self.centre(c)[:, None] + (torch.tanh(r[..., :3]) * .5 + self.w("head.child_init")) * self.cell).flatten(0, 1)
        scale = torch.exp((r[..., 3:6] + base).clamp(base - 4, float(np.log(.02)))).flatten(0, 1)
        quat = F.normalize(r[..., 6:10] + gpu([1, 0, 0, 0]), dim=-1).flatten(0, 1)
        opacity, rgb = torch.sigmoid(r[..., 10] + 2).flatten(), torch.sigmoid(r[..., 11:14]).flatten(0, 1)
        edge = torch.stack([xyz[:, 0] - self.lo[0], self.hi[0] - xyz[:, 0], xyz[:, 1] - self.lo[1], self.hi[1] - xyz[:, 1]]).amin(0)
        fade = (edge / .15).clamp(0, 1)
        opacity = torch.where(table.repeat_interleave(16) & (xyz[:, 2] < -.046), opacity * fade ** 2 * (3 - 2 * fade), opacity)
        keep = opacity > .003
        return [v[keep] for v in (xyz, scale, quat, opacity, rgb)]

    @torch.no_grad()
    def touch(self, o):
        """Touch as the model gives it: 3D points on the pads, with a signal from 0 to 1."""
        c, (D, H, W) = (o["pad"] > 0).nonzero(), self.fine
        if not len(c):
            return torch.zeros(0, 3, device="cuda"), torch.zeros(0, device="cuda")
        v = torch.cat([o["feat"], o["pad"][None, None], o["press"][None, None]], 1)
        place = torch.stack([c[:, 2] / (W - 1), c[:, 1] / (H - 1), c[:, 0] / (D - 1)], 1).float() * 2 - 1
        x, n = torch.cat([self.around(v, c), place], 1), "tactile_particle_head.mlp"
        for i in (0, 2):
            x = F.silu(self.dense(x, f"{n}.{i}"))
        r = self.dense(x, n + ".4").view(-1, 16, 5)
        keep = r[..., 4].flatten() > 0
        return (self.centre(c)[:, None] + torch.tanh(r[..., :3]) * 2 * self.cell).flatten(0, 1)[keep], torch.sigmoid(r[..., 3]).flatten()[keep]


# --- drawing --------------------------------------------------------------------------------------------------------------

@torch.no_grad()
def splat(xyz, scale, quat, opacity, rgb, V, K, W, H):
    """Gaussians, front to back: every one becomes its pixels, sorted by pixel and depth. Returns colour times alpha, and alpha."""
    R, t, (fx, fy, cx, cy) = V[:3, :3], V[:3, 3], (K[0, 0], K[1, 1], K[0, 2], K[1, 2])
    p = xyz @ R.T + t
    keep = p[:, 2] > .05
    (x, y, z), scale, quat, opacity, rgb = p[keep].T, scale[keep], quat[keep], opacity[keep], rgb[keep]
    u, v, (a, b, c, d) = fx * x / z + cx, fy * y / z + cy, quat.T
    rot = torch.stack([1 - 2 * (c * c + d * d), 2 * (b * c - a * d), 2 * (b * d + a * c), 2 * (b * c + a * d), 1 - 2 * (b * b + d * d),
                       2 * (c * d - a * b), 2 * (b * d - a * c), 2 * (c * d + a * b), 1 - 2 * (b * b + c * c)], -1).view(-1, 3, 3)
    J = torch.zeros(len(z), 2, 3, device="cuda")
    J[:, 0, 0], J[:, 0, 2], J[:, 1, 1], J[:, 1, 2] = fx / z, -fx * x / z ** 2, fy / z, -fy * y / z ** 2
    M = J @ (R @ rot * scale[:, None])
    S = M @ M.transpose(1, 2)
    sa, sb, sd = S[:, 0, 0] + .1, S[:, 0, 1], S[:, 1, 1] + .1
    det, rx, ry = sa * sd - sb * sb, (3 * sa.sqrt()).clamp(max=160), (3 * sd.sqrt()).clamp(max=160)
    x0, x1 = (u - rx).floor().clamp(0, W - 1).long(), (u + rx).ceil().clamp(0, W - 1).long()
    y0, y1 = (v - ry).floor().clamp(0, H - 1).long(), (v + ry).ceil().clamp(0, H - 1).long()
    seen = (u > -rx) & (u < W + rx) & (v > -ry) & (v < H + ry) & (det > 0)
    nx = (x1 - x0 + 1) * seen
    n = nx * (y1 - y0 + 1)
    i = torch.repeat_interleave(torch.arange(len(n), device="cuda"), n)
    k = torch.arange(len(i), device="cuda") - (n.cumsum(0) - n)[i]
    px, py = x0[i] + k % nx[i], y0[i] + k // nx[i]
    dx, dy = px + .5 - u[i], py + .5 - v[i]
    w = opacity[i] * torch.exp(-.5 * (sd[i] * dx * dx - 2 * sb[i] * dx * dy + sa[i] * dy * dy) / det[i])
    ok = w > 1 / 400
    i, pix, w = i[ok], (py * W + px)[ok], w[ok].clamp(max=.9999)
    order = torch.argsort(z[i])
    order = order[torch.argsort(pix[order], stable=True)]
    i, pix, w = i[order], pix[order], w[order]
    log = torch.log1p(-w.double())
    before, first = log.cumsum(0) - log, torch.ones_like(pix, dtype=torch.bool)
    first[1:] = pix[1:] != pix[:-1]
    g = (torch.exp(before - before[first][first.cumsum(0) - 1]).float() * w)[:, None]
    colour = torch.zeros(H * W, 3, device="cuda").index_add_(0, pix, g * rgb[i])
    return colour.view(H, W, 3), torch.zeros(H * W, 1, device="cuda").index_add_(0, pix, g).view(H, W, 1)


def dots(xyz, rgb, size, *camera):
    n = len(xyz)
    return splat(gpu(xyz), torch.full((n, 3), size, device="cuda"), gpu([[1, 0, 0, 0]]).expand(n, 4), torch.ones(n, device="cuda"), gpu(rgb), *camera)


def see_through(*layers):
    """Layers from front to back as one picture with a transparent background, for the light and the dark theme."""
    colour, alpha = 0, 0
    for c, a in layers:
        colour, alpha = colour + (1 - alpha) * c, alpha + (1 - alpha) * a
    return Image.fromarray((torch.cat([colour / alpha.clamp(min=1e-4), alpha], -1).clamp(0, 1) * 255).round().byte().cpu().numpy(), "RGBA")


def orbit(target, az, el, radius, W, H, fov):
    az, el = np.deg2rad(az), np.deg2rad(el)
    eye = target + radius * np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    f = (target - eye) / radius
    x = np.cross(f, [0, 0, 1])
    x /= np.linalg.norm(x)
    V, k = np.eye(4), .5 * H / np.tan(np.deg2rad(fov) / 2)
    V[:3, :3] = np.stack([x, np.cross(f, x), f])
    V[:3, 3] = -V[:3, :3] @ eye
    return gpu(V), gpu([[k, 0, W / 2], [0, k, H / 2], [0, 0, 1]]), W, H


def blocks(z, occupied, colours, V, K, W, H, over=2):
    """The latent grid: every occupied cell as a box, painted from back to front."""
    V, K = V.cpu().numpy(), K.cpu().numpy() * [[over], [over], [1]]
    n = np.argwhere(occupied)
    size, eye = (HI - LO) / np.array(z.shape[:0:-1]), -V[:3, :3].T @ V[:3, 3]
    c, rgb = LO + (n[:, ::-1] + .5) * size, colours(z[:, occupied].T)
    faces = []
    for axis, light in ((0, .8), (1, .92), (2, 1.06)):
        q, (a, b) = np.zeros((len(c), 4, 3)), [k for k in range(3) if k != axis]
        q[:, :, a], q[:, :, b], q[:, :, axis] = [-1, 1, 1, -1], [-1, -1, 1, 1], np.sign(eye[axis] - c[:, axis])[:, None]
        p = ((c[:, None] + q * size * .47) @ V[:3, :3].T + V[:3, 3]) @ K.T
        faces.append((p[..., :2] / p[..., 2:], (np.clip(rgb * light, 0, 1) * 255).astype(int)))
    im = Image.new("RGBA", (W * over, H * over))
    draw = ImageDraw.Draw(im)
    for i in np.argsort(-np.linalg.norm(c - eye, axis=1)):
        for uv, col in faces:
            draw.polygon([tuple(p) for p in uv[i]], fill=(*col[i], 255), outline=(*(col[i] * .8).astype(int), 255))
    return im.resize((W, H), Image.LANCZOS)


def feature_colours(z, occupied):
    """Soft colours for the 8 numbers of a cell: their three main directions in this frame."""
    v = z[:, occupied].T
    mean = v.mean(0)
    axes = np.linalg.svd((v - mean)[::7], full_matrices=False)[2][:3].T
    a, b = np.percentile((v - mean) @ axes, (3, 97), axis=0)
    return lambda x: (lambda c: .45 * c + .55 * c.mean(1, keepdims=True) + .02)(.34 + .56 * np.clip(((x - mean) @ axes - a) / (b - a), 0, 1))


def camera_points(f, t):
    """Every camera's depth image as coloured points in the workspace, without the outliers the dataset marks."""
    import av
    xyz, rgb = [], []
    for c in f.attrs["cam_ids"]:
        cam, d = f[f"img/camera_{c}"], f[f"img/camera_{c}/depth"]
        codec = av.CodecContext.create("ffv1", "r")
        codec.height, codec.width, codec.pix_fmt, codec.extradata = int(d.attrs["shape"][1]), int(d.attrs["shape"][2]), "gray16le", bytes(d.attrs["extradata"])
        depth = codec.decode(av.Packet(d[t].tobytes()))[0].to_ndarray(format="gray16le").view(np.float16).astype(np.float32)
        ok = np.unpackbits(cam["filter_mask"][t])[:depth.size].reshape(depth.shape).astype(bool)
        (v, u), K, E = np.nonzero(ok), f[f"cam/camera_{c}/K_ir"][t], f[f"cam/camera_{c}/E_cam2world"][t]
        z = depth[v, u]
        p = np.stack([(u - K[0, 2]) * z / K[0, 0], (v - K[1, 2]) * z / K[1, 1], z], 1) @ E[:3, :3].T + E[:3, 3]
        xyz.append(p)
        rgb.append(cv2.imdecode(cam["rgb_in_ir"][t], 1)[v, u, ::-1] / 255)
    xyz, rgb = np.concatenate(xyz), np.concatenate(rgb)
    inside = ((xyz > LO) & (xyz < HI)).all(1)
    return xyz[inside], rgb[inside]


# --- the pictures and the clip --------------------------------------------------------------------------------------------

def save(im, name, box=None, width=None):
    im = im.crop(box) if box else im
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(IMG / f"world-{name}.webp", quality=90, method=6)
    print(f"world-{name}.webp {im.width} x {im.height}")


def figure_pictures(f, z, predicted, dec):
    """One step, from frame NOW to the next: the input, its latent, the predicted latent and what it decodes to."""
    W, H = 1200, 800
    whole = orbit((LO + HI) / 2 + [0, 0, -.03], -93.4, 28, .74, W, H, 40)
    xyz, rgb = camera_points(f, NOW)
    pads, press = f["tactile_targets/xyz"][NOW].reshape(-1, 3), f["tactile_targets/sig"][NOW].reshape(-1)
    print(f"{len(xyz)} camera points, {len(pads)} touch points")
    save(see_through(dots(pads, VIRIDIS(press)[:, :3], .0011, *whole), dots(xyz, rgb, .0009, *whole)), "scene", SCENE, 520)
    mid = pads.reshape(4, -1, 3).mean(1).mean(0)
    close = orbit(mid, -93.4, 28, .74, W // 2, H // 2, 15)
    near = (abs(xyz - mid) < .2).all(1)
    pale = lambda c: c * .35 + .62
    save(see_through(dots(pads, VIRIDIS(press)[:, :3], .0008, *close), dots(xyz[near], pale(rgb[near]), .0009, *close)), "tips", TIPS, 360)
    nxt = predicted[0].numpy()
    now, after = dec.cells(z[NOW]), dec.cells(nxt)
    occupied = now["coarse"].cpu().numpy()
    colours = feature_colours(z[NOW], occupied)
    save(blocks(z[NOW], occupied, colours, *whole), "grid", SCENE, 520)
    save(blocks(nxt, after["coarse"].cpu().numpy(), colours, *whole), "next", SCENE, 520)
    g = dec.gaussians(after)
    r = f["render/camera_1"]
    K = gpu(r["K"][NOW + 1])
    save(see_through(splat(*g, gpu(r["viewmat"][NOW + 1]), K, 750, 600)), "view", (0, 150, 750, 600), 480)
    p, s = dec.touch(after)
    xyz, scale, quat, opacity, rgb = g
    near = ((xyz - gpu(mid)).abs() < .2).all(1)
    save(see_through(dots(p.cpu(), VIRIDIS(s.cpu())[:, :3], .0008, *close), splat(xyz[near], scale[near], quat[near], opacity[near], pale(rgb[near]), *close)), "feel", TIPS, 360)


SCENE, TIPS = (90, 60, 1090, 700), (95, 65, 515, 345)      # crops of the pictures above, in pixels
SCALE, TOP, SIDE, CLIP_H = .64, 96, 480, 288                    # camera 1's picture in the clip: scale, first row, width, height


def touch_maps(m, k=7, gap=8, pad=10, paper=(238, 240, 244)):
    """The left hand's two fingers on the left, the right hand's on the right, as in the camera's picture."""
    im = np.full((24 * k + gap + 2 * pad, SIDE, 3), paper, np.uint8)
    for i, p in enumerate((2, 0, 3, 1)):
        y, x = pad + i // 2 * (12 * k + gap), (SIDE - 64 * k - gap) // 2 + i % 2 * (32 * k + gap)
        im[y:y + 12 * k, x:x + 32 * k] = (VIRIDIS(m[p].reshape(12, 32))[..., :3] * 255).round().astype(np.uint8).repeat(k, 0).repeat(k, 1)
    return im


def clip(f, predicted, dec, work):
    """One picture per predicted moment: recorded on the left, predicted on the right, touch maps below."""
    r, taxels, signal, part, parts = f["render/camera_1"], f["tactile_targets/xyz"], f["tactile_targets/sig"], *PART
    for k in range(part, len(predicted), parts):
        t = NOW + 1 + k
        real = cv2.resize(cv2.imdecode(r["jpg"][t], 1)[..., ::-1], None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_AREA)[TOP:TOP + CLIP_H, :SIDE]
        o = dec.cells(predicted[k])
        K = gpu(r["K"][t]) * gpu([[SCALE], [SCALE], [1]])
        K[1, 2] -= TOP
        colour, alpha = splat(*dec.gaussians(o), gpu(r["viewmat"][t]), K, SIDE, CLIP_H)
        drawn = ((colour + 1 - alpha).clamp(0, 1) * 255).round().byte().cpu().numpy()
        p, s = dec.touch(o)                 # each taxel shows the nearest predicted touch point
        m = s[torch.cdist(gpu(taxels[t].reshape(-1, 3)), p).argmin(1)].view(4, 384).cpu().numpy() if len(p) else np.zeros((4, 384))
        half = lambda *a: np.concatenate(a)
        im = np.concatenate([half(real, touch_maps(signal[t])), np.full((CLIP_H + 196, 8, 3), 255, np.uint8), half(drawn, touch_maps(m))], 1)
        Image.fromarray(im).save(work / f"{k:03d}.png")


def encode(work):
    """Writes how far ahead each moment is onto the empty corner of the table. Twice real speed: the recordings have 10 frames a second."""
    font, frames = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19), []
    for k, path in enumerate(sorted(work.glob("[0-9][0-9][0-9].png"))):
        im = Image.open(path).convert("RGB")
        ImageDraw.Draw(im).text((SIDE + 8 + 12, CLIP_H - 12), f"{(k + 1) / 10:.1f} s ahead", (70, 78, 92), font, anchor="ls")
        frames.append(im)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % frames[0].size, "-r", "20", "-i", "-",
                    "-c:v", "libx264", "-preset", "veryslow", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(VIDEO)],
                   input=b"".join(im.tobytes() for im in frames), check=True)
    save(frames[100], "clip")


def trial(video):
    """The tutorial's trial run: the prediction above the recording, 1, 3, 5 and 8 seconds ahead, from the second camera."""
    v, columns = cv2.VideoCapture(video), []
    for seconds in (1, 3, 5, 8):
        v.set(cv2.CAP_PROP_POS_FRAMES, 10 * seconds - 1)
        frame = v.read()[1][:, 650:, ::-1]                      # the first camera's picture is 650 pixels wide
        half, gap = len(frame) // 2, np.full((8, frame.shape[1], 3), 255, np.uint8)
        column = np.concatenate([frame[50:half - 20], gap, frame[half + 50:-20]])
        columns += [column, np.full((len(column), 8, 3), 255, np.uint8)]
    save(Image.fromarray(np.concatenate(columns[:-1], 1)), "trial", width=1360)


def tag_versions():
    """A new version tag for every changed file, so that browsers don't show a cached one."""
    tag = lambda m: f"{m[1]}?v={hashlib.sha1((DOC / m[1].removeprefix('/doc/')).read_bytes()).hexdigest()[:8]}"
    PAGE.write_text(re.sub(r"(/doc/assets/(?:img/world-[\w-]+\.webp|video/world-models\.mp4))(?:\?v=\w+)?", tag, PAGE.read_text()))


PART = (0, 1)


def main():
    global PART
    if sys.argv[1] == "trial":
        trial(sys.argv[2])
        return tag_versions()
    checkpoints, work = Path(sys.argv[1]), Path(sys.argv[3])
    jobs = sys.argv[5] if len(sys.argv) > 5 else "pictures,clip,encode"       # "clip:0/3" draws every third frame, to share the work
    f = h5py.File(sys.argv[2])
    with h5py.File(checkpoints / "seed_episode_10.h5") as s:
        z, actions = read_latents(s), s["action"][:]
    predicted, dec = predict(checkpoints / "dynamics.pth", z, actions), Decoder(checkpoints / "vae.pth")
    torch.cuda.empty_cache()
    for job in jobs.split(","):
        if job == "pictures":
            figure_pictures(f, z, predicted, dec)
            unused = {k for k in dec.p if k not in dec.used and not k.startswith(("encoder.", "voxel_grid.", "bounds_", "spacing_", "decoder.rgb_head"))}
            assert not unused, unused       # rgb_head colours the cells themselves, which the page doesn't show
        elif job.startswith("clip"):
            PART = tuple(map(int, job[5:].split("/"))) if ":" in job else (0, 1)
            clip(f, predicted, dec, work)
        elif job == "encode":
            encode(work)
    tag_versions()


if __name__ == "__main__":
    main()
