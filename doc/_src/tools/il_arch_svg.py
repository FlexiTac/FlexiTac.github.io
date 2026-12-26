"""Draw the architecture figures on Imitation learning (ACT, Diffusion Policy, 3D-ViTac), VLA (SmolVLA, Pi0.5),
Pretraining (Touch in the Wild's encoder) and World models (3D World Simulator) as inline, theme-aware SVG.

    python3 doc/_src/tools/il_arch_svg.py

Redrawn from LeFlexiTac's figures (assets/architectures/act.png and dp.png, adapted from Zhao et al., 2023 and
Chi et al., 2023) so that every label matches TNA001-AI/lerobot_tactile at 6e59779 and LeFlexiTac's commands:
ACT with --policy.n_tactile_tokens=4 at 224 x 224, Diffusion Policy with --policy.tactile_feature_dim=64,
--policy.frame_stride=3 and DDIM with 16 inference steps.

The SVG uses CSS classes (.arch ... in doc/assets/docs.css) so it follows the light and dark themes. It is written
into pages/robot-learning/imitation-learning/separate-encoder.md between the <!-- arch:act --> / <!-- /arch:act --> and
<!-- arch:dp --> / <!-- /arch:dp --> markers. The camera and tactile thumbnails (img/il-arch-cam.webp,
img/il-arch-tac.webp) are cropped from LeFlexiTac's ACT figure.

The 3D-ViTac figure (<!-- arch:vitac --> markers, in pages/robot-learning/imitation-learning/3d-space.md) is redrawn from Figure 3 of the 3D-ViTac paper (Huang et al., CoRL
2024, arXiv 2410.24091) with that figure's own point-cloud renders (img/il-3dv-*.webp, cropped from the authors'
method_v5.pptx). Its numbers are the paper's for the two-arm tasks: 512 visual points (Sec. 4.2), 4 pads x 256 taxels,
PointNet++ to 256 features (App. B.4).

The SmolVLA and Pi0.5 figures (<!-- arch:smolvla --> and <!-- arch:pi05 --> markers, in pages/robot-learning/vla.md) share
one layout, vla(), so that readers only have to learn it once. They replace LeFlexiTac's smolvla.png and pi05.png (after
Shukor et al., 2025 and Physical Intelligence, 2025), and their labels match lerobot_tactile at 6e59779 and LeFlexiTac's
commands: one camera, one 12 x 32 sensor, 4 (SmolVLA) and 32 (Pi0.5) tactile tokens, 10 fps. Tokens are drawn in the
order the code joins them. SmolVLA: image, instruction, touch, joints, with the whole VLM frozen (train_expert_only).
Pi0.5: image, touch, then a text prompt that holds the instruction and the joint positions; everything trains.

The Pretraining figure (<!-- arch:pretrain --> markers, in pages/robot-learning/pretraining.md) follows Touch in the Wild
(arXiv 2507.15062) and XinyueZhuXY/touch_in_the_wild at 2a94626: pretrain_mae/pretrain_mae_model.py with
attention_type=cls and predict_channel=1 for the encoder and decoder, diffusion_policy/model/vision/timm_obs_encoder.py
for the policy. Its pictures (img/pretrain-*.webp) are a real frame and what the released encoder rebuilds from it;
pretrain_figs.py makes them.

The World models figure (<!-- arch:world --> markers, in pages/robot-learning/world-models.md) follows
jwang771/3d-world-simulator at e17a08a for its Part Assembly task. Where the paper (arXiv 2611.04492) and the code differ, it
follows the code: a 64 x 16 x 64 latent grid and 8 past latents. Its pictures (img/world-*.webp) are a real moment and what the
released model predicts one step later; world_figs.py makes them.
Standard library only.
"""
import hashlib
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAGES = ROOT / "doc/_src/pages/robot-learning"
CAM, TAC = "/doc/assets/img/il-arch-cam.webp", "/doc/assets/img/il-arch-tac.webp"
IMG = ROOT / "doc/assets/img"
PT = {k: f"/doc/assets/img/pretrain-{k}.webp?v=" + hashlib.sha1((IMG / f"pretrain-{k}.webp").read_bytes()).hexdigest()[:8]
      for k in ("cam", "hidden", "rebuilt", "real")}
WM = {k: f"/doc/assets/img/world-{k}.webp?v=" + hashlib.sha1((IMG / f"world-{k}.webp").read_bytes()).hexdigest()[:8]
      for k in ("scene", "tips", "grid", "next", "view", "feel")}
V3D = {k: f"/doc/assets/img/il-3dv-{k}.webp" for k in ("raw", "visual", "maps", "tactile", "fused")}
ACTION_FILLS = ["#ee9a8f", "#f5c98a", "#f3e59a", "#a9d99b", "#e7a1c9"]


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.label, self.parts = w, h, label, []

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, cls="b", rx=6, extra=""):
        self.add(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"{extra}/>')

    def text(self, x, y, s, cls="", anchor="middle"):
        c = f' class="{cls}"' if cls else ""
        self.add(f'<text{c} x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>')

    def arrow(self, pts, cls="ln", head=True):
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        self.add(f'<path class="{cls}" d="{d}"/>')
        if head:
            (x0, y0), (x1, y1) = pts[-2], pts[-1]
            if x1 == x0:
                s = 1 if y1 > y0 else -1
                tri = [(x1, y1), (x1 - 4, y1 - 7 * s), (x1 + 4, y1 - 7 * s)]
            else:
                s = 1 if x1 > x0 else -1
                tri = [(x1, y1), (x1 - 7 * s, y1 - 4), (x1 - 7 * s, y1 + 4)]
            t = " t" if cls.endswith(" t") else ""
            self.add(f'<path class="ah{t}" d="M' + " L".join(f"{x} {y}" for x, y in tri) + ' Z"/>')

    def trap(self, x, y, w, h, inset, cls="enc"):
        """An encoder: a trapezoid that narrows to the right."""
        pts = [(x, y), (x + w, y + inset), (x + w, y + h - inset), (x, y + h)]
        self.add(f'<path class="{cls}" d="M' + " L".join(f"{a} {b}" for a, b in pts) + ' Z"/>')

    def tokens(self, x, ys, cls="tok", size=14):
        for y in ys:
            self.add(f'<rect class="{cls}" x="{x}" y="{y}" width="{size}" height="{size}" rx="2"/>')

    def vdots(self, x, y):
        for k in range(3):
            self.add(f'<circle class="dot" cx="{x}" cy="{y + 5 * k}" r="1.4"/>')

    def hdots(self, x, y):
        for k in range(3):
            self.add(f'<circle class="dot" cx="{x + 5 * k}" cy="{y}" r="1.4"/>')

    def svg(self):
        body = "\n".join(self.parts)
        return (f'<svg class="arch" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'role="img" aria-label="{self.label}">\n{body}\n</svg>')


def sub(base, s):
    return f'{base}<tspan class="sub" dy="3">{s}</tspan><tspan dy="-3">​</tspan>'


def sup(base, s):
    return f'{base}<tspan class="sub" dy="-6">{s}</tspan><tspan dy="6">​</tspan>'


def act():
    g = Svg(720, 414, "ACT with touch, as in LeFlexiTac. The policy, in training and on the robot: a ResNet-18 turns the 224 by 224 camera image into 49 "
            "tokens; the tactile CNN turns the 12 by 32 map into one vector that a linear layer expands into 4 "
            "tokens; the joint positions and the latent z become one token each. A 4-layer transformer encoder "
            "reads all 55 tokens; a 1-layer decoder turns 100 learned queries into 100 actions. In training only, "
            "a CVAE encoder turns the joint positions and the demonstrated actions into z; it never sees touch, "
            "and z is zero on the robot.")
    g.text(0, 12, "The policy, in training and on the robot", "cap", "start")
    # inputs
    g.add(f'<image href="{CAM}" x="0" y="24" width="104" height="78" preserveAspectRatio="xMidYMid slice"/>')
    g.add(f'<image href="{TAC}" x="0" y="127" width="104" height="39" preserveAspectRatio="none"/>')
    g.rect(0, 186, 104, 28)
    g.text(52, 204, "Joint positions")
    g.rect(0, 232, 104, 28, "b dash")
    g.text(52, 250, "Latent z")
    # encoders
    for y in (63, 146.5):
        g.arrow([(106, y), (116, y)])
    g.trap(118, 41, 100, 44, 9)
    g.text(168, 67, "ResNet-18")
    g.trap(118, 126, 100, 41, 8, "enc t")
    g.text(168, 151, "Tactile CNN", "tt")
    g.arrow([(106, 200), (136, 200)])
    g.rect(138, 188, 60, 24, "b", 4)
    g.text(168, 204, "Linear")
    g.arrow([(106, 246), (136, 246)])
    g.rect(138, 234, 60, 24, "b", 4)
    g.text(168, 250, "Linear")
    # token groups
    tx = 300
    g.arrow([(220, 63), (294, 63)])
    g.text(257, 56, "49 tokens", "mut")
    g.text(257, 79, "7 × 7 cells", "mut")
    g.text(257, 93, "1 × 1 conv", "mut")
    g.tokens(tx, [28, 46])
    g.vdots(tx + 7, 66)
    g.tokens(tx, [82])
    g.arrow([(220, 146.5), (294, 146.5)])
    g.text(257, 140, "4 tokens", "tt sm")
    g.text(257, 161, "512 → Linear", "tt sm")
    g.tokens(tx, [112, 129, 146, 163], "tok t")
    g.arrow([(200, 200), (294, 200)])
    g.text(247, 194, "1 token", "mut")
    g.tokens(tx, [193])
    g.arrow([(200, 246), (294, 246)])
    g.text(247, 240, "1 token", "mut")
    g.tokens(tx, [239])
    # encoder and decoder
    for y in (63, 146.5, 200, 246):
        g.arrow([(316, y), (334, y)])
    g.rect(336, 22, 104, 240, "blk", 10)
    g.text(388, 128, "Transformer")
    g.text(388, 144, "encoder")
    g.text(388, 166, "4 layers", "mut")
    g.text(388, 228, "55 tokens,", "mut")
    g.text(388, 242, "512 numbers each", "mut")
    g.arrow([(440, 142), (484, 142)])
    g.rect(486, 72, 100, 140, "blk", 10)
    g.text(536, 136, "Transformer")
    g.text(536, 152, "decoder")
    g.text(536, 174, "1 layer", "mut")
    g.tokens(500, [232], "tok q")
    g.tokens(518, [232], "tok q")
    g.tokens(536, [232], "tok q")
    g.hdots(556, 239)
    g.tokens(572, [232], "tok q")
    g.arrow([(536, 230), (536, 214)])
    g.text(536, 262, "100 learned queries", "mut")
    # actions
    g.arrow([(586, 142), (636, 142)])
    g.text(611, 135, "Linear", "mut")
    for k, y in enumerate([86, 104, 122, 140]):
        g.add(f'<rect class="act" x="642" y="{y}" width="14" height="14" rx="2" fill="{ACTION_FILLS[k]}"/>')
    g.vdots(649, 162)
    g.add(f'<rect class="act" x="642" y="178" width="14" height="14" rx="2" fill="{ACTION_FILLS[4]}"/>')
    g.text(649, 74, "100 actions", "")
    g.text(649, 210, "joint targets", "mut")
    # training only
    g.rect(0, 300, 604, 108, "train", 10)
    g.text(14, 320, "Training only: the CVAE encoder", "cap", "start")
    g.text(14, 336, "No touch here. On the robot, z is zero.", "mut", "start")
    g.tokens(24, [358], "tok cls")
    g.tokens(62, [358])
    for k in range(4):
        g.add(f'<rect class="act" x="{104 + 18 * k}" y="358" width="14" height="14" rx="2" fill="{ACTION_FILLS[k]}"/>')
    g.hdots(178, 365)
    g.add(f'<rect class="act" x="196" y="358" width="14" height="14" rx="2" fill="{ACTION_FILLS[4]}"/>')
    g.text(31, 392, "CLS", "mut")
    g.text(69, 392, "joints", "mut")
    g.text(157, 392, "demonstrated actions", "mut")
    g.arrow([(216, 365), (244, 365)])
    g.rect(246, 343, 140, 44, "blk", 8)
    g.text(316, 362, "Transformer encoder")
    g.text(316, 377, "4 layers", "mut")
    g.arrow([(386, 365), (398, 365)])
    g.tokens(400, [358], "tok")
    g.text(424, 369, "z", "", "start")
    g.arrow([(407, 356), (407, 280), (52, 280), (52, 262)], "ln dash")
    return g.svg()


def dp():
    g = Svg(720, 446, "Diffusion Policy with touch, as in LeFlexiTac. The observation: for two steps 0.1 s apart, a "
            "ResNet-18 with spatial softmax turns the camera image into 64 numbers, the tactile CNN turns the map "
            "into 64, and the 6 joint positions go in as they are: 268 numbers. With a 128-number embedding of the "
            "noise level k they condition every block of a 1D-convolution U-Net through FiLM: a linear layer gives "
            "a scale a and a shift b for its features. The U-Net predicts the noise in a noisy 16-step action chunk; a DDIM step "
            "removes part of it. After 16 passes the chunk is clean, and the robot runs 8 of its 16 actions.")
    g.text(0, 12, "Denoising, repeated", "cap", "start")
    # noisy chunk A^k
    cells = []
    for r in range(6):
        for c in range(16):
            shade = ((r * 7 + c * 13) % 5) / 5
            cells.append(f'<rect class="nz" x="{c * 6}" y="{84 + r * 6}" width="6" height="6" opacity="{0.35 + 0.6 * shade:.2f}"/>')
    g.add("\n".join(cells))
    g.text(48, 74, sup("A", "k") + ": noisy chunk")
    g.text(48, 134, "16 steps × 6 joints", "mut")
    # U-Net bars
    g.arrow([(98, 102), (124, 102)])
    xs = [128, 176, 224, 272, 320, 368]
    hs = [100, 74, 48, 48, 48, 74]
    for x, h in zip(xs, hs):
        g.rect(x, 102 - h / 2, 28, h, "blk", 4)
        g.text(x + 14, 106, "<tspan>a·x+b</tspan>", "tiny")
    for a, b in ((1, 5), (2, 4)):
        x0, x1 = xs[a] + 14, xs[b] + 14
        top = 102 - hs[a] / 2 - 4
        g.add(f'<path class="skip" d="M{x0} {top} C{x0} {top - 18}, {x1} {top - 18}, {x1} {top}"/>')
    for (x, h), (x2, _) in zip(list(zip(xs, hs))[:-1], list(zip(xs, hs))[1:]):
        g.arrow([(x + 28, 102), (x2 - 1, 102)], "ln thin", head=False)
    g.text(262, 214, "U-Net: 1D convolutions over the steps, 16 → 8 → 4 and back", "mut")
    # output: noise -> DDIM step -> loop
    g.arrow([(396, 102), (432, 102)])
    g.text(414, 95, "noise", "mut")
    g.rect(434, 78, 132, 48, "b", 8)
    g.text(500, 98, "DDIM step:")
    g.text(500, 114, "remove some noise", "")
    g.arrow([(500, 78), (500, 30), (48, 30), (48, 62)], "ln")
    g.text(274, 24, "a less noisy chunk goes back in: 16 passes on the robot", "mut")
    g.arrow([(566, 102), (592, 102)])
    g.text(579, 95, "last", "mut")
    g.rect(594, 78, 126, 48, "b", 8)
    g.text(657, 98, "Clean chunk")
    g.text(657, 114, "16 actions", "mut")
    g.text(657, 144, "the robot runs 8,", "mut")
    g.text(657, 158, "then looks again", "mut")
    # FiLM bus: the condition goes up into every block
    bus = 196
    for x, h in zip(xs, hs):
        g.arrow([(x + 14, bus), (x + 14, 102 + h / 2 + 2)], "ln thin")
    g.add(f'<path class="ln" d="M{xs[0] + 14} {bus} L500 {bus} L500 298"/>')
    g.text(512, 226, "FiLM in every block: a Linear layer", "mut", "start")
    g.text(512, 240, "gives a scale a and a shift b,", "mut", "start")
    g.text(512, 254, "and its features x become a·x + b", "mut", "start")
    # observation card
    g.text(0, 236, "Observation, for 2 steps 0.1 s apart", "cap", "start")
    g.rect(0, 246, 400, 196, "train", 10)
    g.add(f'<image href="{CAM}" x="14" y="258" width="84" height="63" preserveAspectRatio="xMidYMid slice"/>')
    g.arrow([(100, 289.5), (110, 289.5)])
    g.trap(112, 266, 124, 47, 9)
    g.text(174, 287, "ResNet-18 +")
    g.text(174, 301, "spatial softmax")
    g.add(f'<image href="{TAC}" x="14" y="337" width="84" height="31.5" preserveAspectRatio="none"/>')
    g.arrow([(100, 352.5), (110, 352.5)])
    g.trap(112, 332, 124, 41, 8, "enc t")
    g.text(174, 357, "Tactile CNN", "tt")
    g.rect(14, 392, 84, 28)
    g.text(56, 410, "Joints")
    for y, lab, cls in ((289.5, "64", "mut"), (352.5, "64", "tt"), (406, "6, as they are", "mut")):
        x0 = 238 if y < 400 else 100
        g.arrow([(x0, y), (318, y)])
        g.text(278 if y < 400 else 209, y - 6, lab, cls)
    g.rect(320, 262, 26, 168, "obs", 4)
    g.add('<text class="obs-t" x="333" y="346" text-anchor="middle" transform="rotate(-90 333 346)">'
          + sub("O", "t") + ": 2 × 134 = 268</text>")
    # condition: O_t and the noise level k
    g.arrow([(346, 320), (438, 320)])
    g.rect(440, 300, 120, 40, "obs", 6)
    g.text(500, 318, "Condition")
    g.text(500, 332, "268 + 128 = 396", "mut")
    g.rect(440, 380, 120, 44, "b", 8)
    g.text(500, 398, "Noise level k")
    g.text(500, 413, "→ 128 numbers", "mut")
    g.arrow([(500, 380), (500, 342)])
    return g.svg()


def vitac():
    g = Svg(720, 326, "3D-ViTac's policy. Three RGB-D cameras give a raw point cloud, which is cropped to the workspace "
            "and reduced to 512 visual points by farthest point sampling. The four pads' 16 by 16 tactile maps and the "
            "robot's joint positions give 1,024 tactile points: forward kinematics places each taxel in 3D, and each "
            "point keeps its reading. Both sets are joined into one point cloud of 1,536 points in the robot's base "
            "frame, each flagged visual or tactile. A PointNet++ encoder turns it into 256 numbers, which condition a "
            "Diffusion Policy that denoises a sequence of joint positions.")

    def tile(x, y, w, h, key, pad=6):
        g.rect(x, y, w, h, "ph", 8)
        g.add(f'<image href="{V3D[key]}" x="{x + pad}" y="{y + pad}" width="{w - 2 * pad}" height="{h - 2 * pad}" '
              'preserveAspectRatio="xMidYMid meet"/>')

    # vision (top row)
    g.text(0, 12, "Vision", "cap", "start")
    tile(0, 22, 140, 120, "raw")
    g.text(70, 158, "Raw point cloud")
    g.text(70, 171, "3 RGB-D cameras, merged", "mut")
    g.text(181, 66, "crop to the", "mut")
    g.text(181, 78, "workspace", "mut")
    g.arrow([(140, 86), (220, 86)])
    tile(222, 22, 140, 120, "visual")
    g.text(292, 158, "512 visual points")
    g.text(292, 171, "farthest point sampling", "mut")
    # touch (bottom row)
    g.text(0, 196, "Touch", "cap", "start")
    for q in range(4):                      # the four pads' maps, one 16 x 16 tile each (quarters of the strip)
        g.add(f'<svg x="{36 * q}" y="205" width="32" height="32" viewBox="{75 * q} 0 75 75" preserveAspectRatio="none">'
              f'<image href="{V3D["maps"]}" width="300" height="75"/></svg>')
    g.text(70, 252, "Tactile maps, 16 × 16 each", "mut")
    g.rect(0, 262, 140, 26, "b", 6)
    g.text(70, 279, "Joint positions")
    g.add('<path class="ln" d="M140 222 L152 222 L152 275 L140 275"/>')
    g.text(187, 236, "forward", "mut")
    g.text(187, 248, "kinematics", "mut")
    g.arrow([(152, 256), (220, 256)])
    tile(222, 206, 140, 84, "tactile")
    g.text(292, 306, "1,024 tactile points")
    g.text(292, 319, "4 pads × 256 taxels, with readings", "mut")
    # one point cloud
    g.add('<path class="ln" d="M362 86 L381 86 L381 256 L362 256"/>')
    g.arrow([(381, 150), (398, 150)])
    tile(400, 40, 175, 200, "fused")
    g.text(400, 30, "One point cloud", "cap", "start")
    g.text(487, 256, "1,536 points, robot's base frame")
    g.text(487, 270, "each flagged visual or tactile", "mut")
    # policy (right column)
    g.text(600, 30, "Policy", "cap", "start")
    g.arrow([(575, 140), (588, 140), (588, 72), (598, 72)])
    g.rect(600, 40, 120, 64, "blk", 8)
    g.text(660, 62, "PointNet++")
    g.text(660, 77, "3 set abstractions", "mut")
    g.text(660, 91, "→ 256 numbers", "mut")
    g.arrow([(660, 104), (660, 128)])
    g.rect(600, 130, 120, 64, "blk", 8)
    g.text(660, 152, "Diffusion Policy")
    g.text(660, 167, "denoises, conditioned", "mut")
    g.text(660, 181, "on the 256 numbers", "mut")
    g.arrow([(660, 194), (660, 218)])
    for k in range(4):
        g.add(f'<rect class="act" x="{619 + 18 * k}" y="222" width="14" height="14" rx="2" fill="{ACTION_FILLS[k]}"/>')
    g.hdots(691, 229)
    g.add(f'<rect class="act" x="705" y="222" width="14" height="14" rx="2" fill="{ACTION_FILLS[4]}"/>')
    g.text(660, 254, "Action sequence")
    g.text(660, 268, "joint positions", "mut")
    return g.svg()


# --- SmolVLA and Pi0.5 -------------------------------------------------------------------------------------------------

def _step(g, n, x, y, text):
    """A numbered heading, the same number as in the text below the figure."""
    g.add(f'<circle class="no" cx="{x + 9}" cy="{y - 4}" r="9"/>')
    g.text(x + 9, y, str(n), "no-t")
    g.text(x + 25, y, text, "step", "start")


def _curves(x, y, w, h, noisy):
    """The arm's six joints over 50 actions, one line each: jagged for noise, smooth for motion."""
    out = []
    if noisy:
        rnd = random.Random(7)
        for k in range(6):
            mid = 0.117 + 0.153 * k
            pts = [f"{x + w * i / 22:.1f} {y + h * (mid + rnd.uniform(-1, 1) * 0.075):.1f}" for i in range(23)]
            out.append(f'<path class="wav" d="M{" L".join(pts)}"/>')
        return "\n".join(out)
    # each line: where the joint starts, then (target, when it starts moving, when it gets there)
    for start, *moves in ((0.09, (0.18, 0.05, 0.45), (0.09, 0.5, 0.95)), (0.25, (0.36, 0.2, 0.8)),
                          (0.45, (0.52, 0.0, 0.4), (0.43, 0.5, 1.0)), (0.59, (0.67, 0.3, 0.9)),
                          (0.76, (0.82, 0.1, 0.5), (0.75, 0.6, 1.0)), (0.93, (0.89, 0.2, 0.8))):
        pts = []
        for i in range(41):
            t, v, prev = i / 40, start, start
            for target, t0, t1 in moves:
                u = min(1, max(0, (t - t0) / (t1 - t0)))
                v, prev = v + (target - prev) * u * u * (3 - 2 * u), target
            pts.append(f"{x + w * t:.1f} {y + h * v:.1f}")
        out.append(f'<path class="mot" d="M{" L".join(pts)}"/>')
    return "\n".join(out)


def _path(g, p0, p1, p2, p3, n):
    """The gripper's way through the next n actions: a Bezier curve with n dots at equal distances."""
    at = lambda t: tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
    pts = [at(i / 400) for i in range(401)]
    way = [0.0]
    for a, b in zip(pts, pts[1:]):
        way.append(way[-1] + math.dist(a, b))
    g.add('<path class="wav" d="M{} {} C{} {}, {} {}, {} {}"/>'.format(*p0, *p1, *p2, *p3))
    for k in range(n):
        x, y = pts[min(range(401), key=lambda i: abs(way[i] - way[-1] * k / (n - 1)))]
        g.add(f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="2.1"/>')


def vla(label, cols, vlm, expert, arcs, arc_label):
    """One layout for both models. cols: dicts with x, w, head, draw, enc, note, n (tokens), count, touch. arc_label: x and
    the two lines beside the arcs, which join only the inputs that attend to each other (in SmolVLA, not the joints)."""
    W, H = 640, 452
    g = Svg(W, H, label)

    def step(*a):
        _step(g, *a)

    step(1, 0, 14, "Every input becomes tokens")
    # 1. one column per input: picture, encoder, tokens
    for c in cols:
        x, w, cx, t = c["x"], c["w"], c["x"] + c["w"] / 2, c.get("touch")
        if t:
            g.text(cx - 17, 42, c["head"], "tt")
            g.rect(cx + 4, 31, 36, 15, "pill", 7.5)
            g.text(cx + 22, 42, "added", "pill-t")
        else:
            g.text(cx, 42, c["head"])
        c["draw"](g, x, w, cx)
        ew = c.get("ew", min(w, 118))
        g.arrow([(cx, 129 if t else 128), (cx, 141)], "ln t" if t else "ln")
        frozen = c["note"] == "frozen"
        ex = cx - ew / 2
        g.add(f'<path class="enc{" t" if t else " fz" if frozen else ""}" d="M{ex} 143 L{ex + ew} 143 L{ex + ew - 9} 179 L{ex + 9} 179 Z"/>')
        g.text(cx, 158, c["enc"], "tt" if t else "")
        g.text(cx, 171, c["note"], "tt sm" if t else "mut")
        g.arrow([(cx, 179), (cx, 206)], "ln t" if t else "ln")
        g.text(cx + 8, 196, c["count"], "tt sm" if t else "mut", "start")
        # tokens: n squares, or a few squares, dots and one more when there are too many to draw
        size, gap, n = 12, 4, c["n"]
        shown = n if n <= 4 else 6
        tw = shown * size + (shown - 1) * gap
        x0 = cx - tw / 2
        for k in range(shown):
            if n > 4 and k == 4:
                g.hdots(x0 + k * (size + gap) + 1, 214 + size / 2)
                continue
            g.rect(f"{x0 + k * (size + gap):g}", 214, size, size, "tok t" if t else "tok", 2)
    # 2. the vision-language model takes them all as one sequence
    g.parts.insert(0, f'<rect class="blk{" fz" if vlm["frozen"] else ""}" x="0" y="207" width="{W}" height="99" rx="10"/>')
    for (a, b, cls, depth) in arcs:
        g.add(f'<path class="arc{cls}" d="M{a} 230 C{a} {230 + depth}, {b} {230 + depth}, {b} 230"/>')
    for k, ln in enumerate(arc_label[1:]):
        g.text(arc_label[0], 247 + 13 * k, ln, "mut", "start")
    step(2, 14, 280, "The vision-language model reads them as one sequence")
    g.text(39, 296, vlm["note"], "mut", "start")
    # 3. the action expert turns noise into motion
    step(3, 0, 340, "The action expert turns noise into motion")
    ex, ew, ey, eh = 214, 212, 358, 58
    mid = ey + eh / 2
    g.arrow([(ex + ew - 34, 306), (ex + ew - 34, ey - 2)])
    g.text(ex + ew - 24, 336, "features from every layer", "mut", "start")
    g.rect(0, ey, 150, eh, "ph2", 8)
    g.add(_curves(10, ey, 130, eh, True))
    g.text(75, ey + eh + 16, "Random noise")
    g.text(75, ey + eh + 30, "shaped like 50 actions", "mut")
    g.arrow([(150, mid - 8), (ex - 2, mid - 8)])
    g.rect(ex, ey, ew, eh, "blk", 10)
    g.text(ex + ew / 2, mid - 3, "Action expert")
    g.text(ex + ew / 2, mid + 12, expert["note"], "mut")
    g.arrow([(ex + ew, mid - 8), (488, mid - 8)])
    g.rect(490, ey, 150, eh, "ph2", 8)
    g.add(_curves(500, ey, 130, eh, False))
    g.text(565, ey + eh + 16, "50 actions")
    g.text(565, ey + eh + 30, "the next 5 seconds", "mut")
    # the loop
    ly = ey + eh + 22
    g.arrow([(ex + ew, mid + 14), (ex + ew + 22, mid + 14), (ex + ew + 22, ly), (ex - 22, ly), (ex - 22, mid + 14), (ex - 2, mid + 14)])
    g.text(ex + ew / 2, ly - 6, "10 passes, a little less noise each time", "mut")
    return g.svg()


def _camera(g, x, w, cx):
    g.add(f'<image href="{CAM}" x="{cx - 52:g}" y="48" width="104" height="78" preserveAspectRatio="xMidYMid slice"/>')


def _touch(g, x, w, cx):
    g.add(f'<image href="{TAC}" x="{cx - 84:g}" y="49" width="168" height="63" preserveAspectRatio="none"/>')
    g.rect(f"{cx - 84:g}", 49, 168, 63, "frame t", 0)
    g.text(cx, 124, "12 × 32 readings, bright = pressed", "mut")


def _words(lines, small=False):
    def draw(g, x, w, cx):
        g.rect(x, 48, w, 78, "b", 8)
        y0 = 87 + 4 - 15 * (len(lines) - 1) / 2
        for k, ln in enumerate(lines):
            g.text(x + 12 if small else cx, f"{y0 + 15 * k:g}", ln, "", "start" if small else "middle")
    return draw


def _joints(g, x, w, cx):
    g.rect(x, 48, w, 78, "b", 8)
    for k, v in enumerate((0.55, 0.8, 0.35, 0.62, 0.45, 0.25)):     # six joints, each at some position
        bx = cx - 42 + 16.8 * k
        g.add(f'<path class="rail" d="M{bx:g} 60 L{bx:g} 100"/>')
        g.add(f'<circle class="knob" cx="{bx:g}" cy="{100 - 40 * v:g}" r="3.4"/>')
    g.text(cx, 117, "6 numbers", "mut")


def smolvla():
    cols = [
        dict(x=0, w=112, head="Camera image", draw=_camera, enc="Image encoder", note="frozen", n=64, count="64 tokens"),
        dict(x=136, w=158, head="Instruction", draw=_words(["“Grab the pen from", "the bag and place it", "in the basket", "next to it”"]),
             enc="Tokenizer", note="splits it into word pieces", ew=158, n=48, count="up to 48"),
        dict(x=318, w=176, head="Touch", draw=_touch, enc="Tactile CNN", note="trained", ew=118, n=4, count="4 tokens", touch=True),
        dict(x=518, w=122, head="Joint positions", draw=_joints, enc="Linear layer", note="trained", ew=104, n=1, count="1 token"),
    ]
    return vla("SmolVLA with touch, as in LeFlexiTac. Step 1, every input becomes tokens: a frozen image encoder turns the camera "
               "image into 64 tokens, a tokenizer turns the instruction into up to 48, a small tactile CNN, the added and "
               "trained part, turns the 12 by 32 tactile map into 4, and a linear layer turns the 6 joint positions into 1. "
               "Step 2, the frozen vision-language model reads them as one sequence, in this order; image, words and "
               "touch use each other through attention. Step 3, the trained action expert starts from random noise and, "
               "using features from every layer of the model, removes it in 10 passes. The result is 50 actions, the "
               "next 5 seconds.",
               cols, dict(frozen=True, note="This is SmolVLM2, pretrained on images and text. It stays frozen."),
               dict(note="a smaller transformer · trained"),
               [(406, 215, " t", 22), (406, 56, " t", 34), (215, 56, "", 18)],
               (424, "attention: image, words", "and touch use each other"))


def pi05():
    cols = [
        dict(x=0, w=112, head="Camera image", draw=_camera, enc="Image encoder", note="trained", n=256, count="256 tokens"),
        dict(x=136, w=176, head="Touch", draw=_touch, enc="Tactile CNN", note="trained", ew=118, n=32, count="32 tokens", touch=True),
        dict(x=336, w=304, head="Instruction and joint positions, as one text",
             draw=_words(["Task: Grab the pen from the bag and place it", "in the basket next to it,", "State: 131 40 212 88 127 9;"
                          '<tspan class="note" dx="8">← 6 joints, each 0 to 255</tspan>'], small=True),
             enc="Tokenizer", note="splits it into word pieces", ew=158, n=200, count="up to 200"),
    ]
    return vla("Pi0.5 with touch, as in LeFlexiTac. Step 1, every input becomes tokens: an image encoder turns the camera image "
               "into 256 tokens, a small tactile CNN, which is the added part, turns the 12 by 32 tactile map into 32, and a "
               "tokenizer turns one text, holding the instruction and the joint positions as numbers, into up to 200. Step 2, "
               "the vision-language model reads them as one sequence, in this order; image, touch and text use each other "
               "through attention. Step 3, the action expert starts from random noise and, using features from every layer "
               "of the model, removes it in 10 passes. The result is 50 actions, the next 5 seconds. Every part is trained.",
               cols, dict(frozen=False, note="This is PaliGemma, pretrained on images and text, then trained further here."),
               dict(note="a smaller transformer · trained"),
               [(224, 56, " t", 22), (224, 488, " t", 28), (56, 488, "", 40)],
               (500, "attention: image, touch", "and text use each other"))


# --- Pretraining: Touch in the Wild's visuo-tactile encoder --------------------------------------------------------------

def pretrain():
    g = Svg(640, 492, "Touch in the Wild's visuo-tactile encoder. Step 1, 60 to 80 percent of the touch map is hidden, and the camera "
            "image stays whole. Step 2, the encoder turns the image into 768 numbers with CLIP's image encoder, and the touch map "
            "into 768 with a 3-layer CNN; in cross-attention each reads the other, and together they make 1,536 numbers. Step 3, a "
            "small decoder, used only for training, rebuilds the whole touch map from those numbers, and training makes it match the "
            "real one. Step 4, a policy gets a copy of the trained encoder, which keeps training. Nothing is hidden now: from the "
            "encoder's 1,536 numbers for each of the last two moments and the gripper's pose and opening, a Diffusion Policy "
            "predicts the next 16 actions.")

    def picture(key, x, y, w, h, touch=True):
        px = ' class="px"' if touch else ""
        g.add(f'<image{px} href="{PT[key]}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none"/>')
        if touch:
            g.rect(x, y, w, h, "frame t", 0)

    def cross(x0, y0, x1, y1, t=""):
        """An S-curve with an arrowhead that points right."""
        g.add(f'<path class="arc{t}" d="M{x0} {y0} C{x0 + 34} {y0}, {x1 - 40} {y1}, {x1 - 6} {y1}"/>')
        g.add(f'<path class="ah{t}" d="M{x1} {y1} L{x1 - 7} {y1 - 4} L{x1 - 7} {y1 + 4} Z"/>')

    ci, ct = 92, 220                                        # the image row and the touch row
    mid = (ci + ct) // 2
    # 1. the two inputs
    _step(g, 1, 0, 14, "Hide most of the touch")
    g.text(64, 40, "Camera image")
    picture("cam", 18, 46, 92, 92, False)
    g.text(64, 166, "Touch", "tt")
    picture("hidden", 0, 172, 128, 96)
    g.text(64, 283, "60–80% hidden (gray)", "tt sm")
    # 2. the encoder
    _step(g, 2, 190, 14, "Combine image and touch")
    g.rect(190, 26, 250, 272, "blk", 10)
    g.arrow([(112, ci), (204, ci)])
    g.arrow([(130, ct), (204, ct)], "ln t")
    g.trap(206, ci - 27, 94, 54, 8)
    g.text(252, ci - 2, "Image encoder")
    g.text(252, ci + 12, "CLIP ViT-B/16", "mut")
    g.trap(206, ct - 27, 94, 54, 8, "enc t")
    g.text(252, ct - 2, "Tactile CNN", "tt")
    g.text(252, ct + 12, "3 layers", "tt sm")
    for cy, t in ((ci, ""), (ct, " t")):
        g.arrow([(300, cy), (312, cy)], "ln" + t, False)
        g.tokens(314, [cy - 36 + 15 * k for k in range(5)], "tok" + t, 12)
        g.text(320, cy + 51, "768", "mut")
    g.text(384, 60, "Cross-attention")
    g.text(384, 74, "each reads the other", "mut")
    cross(328, ci, 400, mid - 32)
    cross(328, ct, 400, mid + 32, " t")
    cross(328, ci + 14, 400, mid + 18)
    cross(328, ct - 14, 400, mid - 18, " t")
    for k in range(8):
        g.rect(402, mid - 60 + 15 * k + (1.5 if k > 3 else -1.5), 12, 12, "tok" if k < 4 else "tok t", 2)
    g.text(408, mid + 77, "1,536", "mut")
    g.text(408, mid + 89, "numbers", "mut")
    g.text(315, 289, "The encoder: this is what you keep", "cap")
    # 3. the decoder
    _step(g, 3, 462, 14, "Rebuild the whole map")
    g.arrow([(414, mid), (460, mid)])
    g.add(f'<path class="enc drop" d="M462 {mid - 19} L522 {mid - 27} L522 {mid + 27} L462 {mid + 19} Z"/>')
    g.text(492, mid - 2, "Decoder")
    g.text(492, mid + 12, "2 layers", "mut")
    g.text(492, mid + 44, "only for", "mut")
    g.text(492, mid + 56, "training", "mut")
    g.arrow([(522, mid), (536, mid)])
    g.text(589, mid - 47, "Rebuilt", "tt")
    picture("rebuilt", 538, mid - 39, 102, 76.5)
    g.text(589, mid + 55, "↕ made to match", "mut")
    picture("real", 538, mid + 63, 102, 76.5)
    g.text(589, mid + 155, "Real", "tt")
    # 4. the encoder in a policy: two moments, whole maps
    y = 400
    _step(g, 4, 0, 346, "Use the encoder in a policy")
    for x, w, h in ((0, 68, 68), (80, 90, 67.5)):           # the moment before, behind the current one
        g.rect(x + 5, y - 39, w, h, "ph2", 0)
    picture("cam", 0, y - 34, 68, 68, False)
    picture("real", 80, y - 34, 90, 67.5)
    g.text(87, y + 50, "last two moments, nothing hidden", "mut")
    g.arrow([(180, y), (222, y)])
    g.rect(224, y - 30, 110, 60, "blk", 10)
    g.text(279, y - 2, "Encoder")
    g.text(279, y + 12, "keeps training", "mut")
    g.arrow([(279, 298), (279, y - 32)])
    g.text(287, 334, "copied", "mut", "start")
    g.arrow([(334, y), (408, y)])
    g.text(370, y - 7, "2 × 1,536", "mut")
    g.rect(410, y - 30, 108, 60, "blk", 10)
    g.text(464, y + 4, "Diffusion Policy")
    g.text(464, y + 74, "Gripper pose and opening")
    g.arrow([(464, y + 60), (464, y + 32)])
    g.arrow([(518, y), (536, y)])
    g.rect(538, y - 30, 102, 60, "ph2", 8)
    _path(g, (550, y + 17), (572, y - 42), (604, y - 28), (628, y + 13), 16)
    g.text(589, y + 50, "Next 16 actions")
    return g.svg()


# --- World models: 3D World Simulator --------------------------------------------------------------------------------------

def world():
    g = Svg(640, 476, "3D World Simulator with touch. Step 1, one 3D scene: about 750,000 points from the depth cameras and 1,536 touch "
            "points, one per taxel, lie in the same space. Step 2, an encoder squeezes the scene into a grid of 64 by 16 by 64 cells "
            "with 8 numbers each, one grid per moment. Step 3, the dynamics model, a 3D U-Net, takes the last 8 grids and the robot's "
            "actions and predicts the next grid, 0.1 seconds later. The first 8 grids are real; after that the model's own "
            "predictions go back in, again and again. Step 4, a decoder turns any grid back into camera views from any angle and "
            "into 3D touch points.")

    def panel(key, x, y, w, h, t=""):
        """A picture on a light panel, so that the black robot arms stay visible in the dark theme."""
        g.rect(x, y, w, h, "ph" + t, 6)
        g.add(f'<image href="{WM[key]}" x="{x + 2}" y="{y + 2}" width="{w - 4}" height="{h - 4}" preserveAspectRatio="xMidYMid meet"/>')

    def frame(x, y, w, h):
        g.rect(x, y, w, h, "frame t", 6)

    # 1. one 3D scene, and a close-up of its touch points
    _step(g, 1, 0, 14, "Put sight and touch in one 3D scene")
    sx, sy, sw, sh = 0, 26, 212, 137
    panel("scene", sx, sy, sw, sh)
    zx0, zy0, zx1, zy1 = (round(v, 1) for v in (sx + 2 + .3901 * (sw - 4), sy + 2 + .4331 * (sh - 4), sx + 2 + .6821 * (sw - 4), sy + 2 + .7372 * (sh - 4)))
    cx, cy, cw, ch = 232, 40, 144, 97
    g.add(f'<path class="zoom" d="M{zx1} {zy0} L{cx} {cy + 5} M{zx1} {zy1} L{cx} {cy + ch - 5}"/>')
    g.rect(zx0, zy0, round(zx1 - zx0, 1), round(zy1 - zy0, 1), "frame t", 2)
    panel("tips", cx, cy, cw, ch)
    frame(cx, cy, cw, ch)
    g.text(sx + sw / 2, 179, "Camera points")
    g.text(sx + sw / 2, 192, "750,000 per moment", "mut")
    g.text(cx + cw / 2, 153, "Touch points", "tt")
    g.text(cx + cw / 2, 166, "1,536, one per taxel", "tt sm")
    # 2. the encoder
    _step(g, 2, 404, 14, "Squeeze it into a small grid")
    mid = 89
    g.arrow([(378, mid), (398, mid)])
    g.trap(400, mid - 31, 72, 62, 9)
    g.text(436, mid - 1, "Encoder")
    g.text(436, mid + 12, "sparse CNN", "mut")
    g.arrow([(472, mid), (484, mid)])
    lx, lw, lh = 486, 154, 100
    panel("grid", lx, mid - lh / 2, lw, lh)
    g.text(lx + lw / 2, 153, "64 × 16 × 64 cells")
    g.text(lx + lw / 2, 166, "8 numbers in each", "mut")
    # the grids flow left to the stack: real ones first, then the model's own
    line, top, nx, nw, nh = 222, 272, 316, 118, 77
    g.arrow([(lx + lw / 2, 174), (lx + lw / 2, line), (62, line), (62, top - 10)])
    g.add(f'<circle class="dot" cx="{nx + nw / 2}" cy="{line}" r="2.6"/>')
    g.arrow([(nx + nw / 2, top - 2), (nx + nw / 2, line)], "ln", False)
    g.text((nx + nw / 2 + lx + lw / 2) / 2, line - 7, "real grids to start with", "mut")
    g.text((62 + nx + nw / 2) / 2, line - 7, "then its own predictions, again and again", "mut")
    # 3. the dynamics model
    _step(g, 3, 160, 253, "Predict the next grid")
    for k in (2, 1, 0):
        if k:
            g.rect(6 * k, top - 4 * k, 108, 71, "ph", 6)
        else:
            panel("grid", 0, top, 108, 71)
    g.text(58, top + 86, "The last 8 grids")
    g.text(58, top + 99, "0.8 seconds", "mut")
    uy = top + nh / 2
    g.arrow([(122, uy), (166, uy)])
    g.rect(168, uy - 34, 116, 68, "blk", 10)
    g.text(226, uy - 2, "Dynamics model")
    g.text(226, uy + 12, "3D U-Net", "mut")
    g.rect(0, 392, 118, 50, "ph2", 8)
    g.add(_curves(9, 392, 100, 50, False))
    g.text(58, 458, "The robot's actions")
    g.text(58, 471, "14 numbers per step", "mut")
    g.arrow([(118, 417), (226, 417), (226, uy + 36)])
    g.arrow([(284, uy), (nx - 2, uy)])
    panel("next", nx, top, nw, nh)
    g.text(nx + nw / 2, top + nh + 15, "The next grid")
    g.text(nx + nw / 2, top + nh + 28, "0.1 seconds later", "mut")
    # 4. the decoder
    _step(g, 4, 452, 253, "Decode sight and touch")
    g.arrow([(nx + nw, uy), (450, uy)])
    g.add(f'<path class="enc" d="M452 {uy - 21} L510 {uy - 30} L510 {uy + 30} L452 {uy + 21} Z"/>')
    g.text(481, uy + 4, "Decoder")
    ox, ow = 530, 110
    panel("view", ox, 264, ow, 68)
    g.text(ox + ow / 2, 347, "Camera views")
    g.text(ox + ow / 2, 360, "from any angle", "mut")
    panel("feel", ox, 374, ow, 75)
    frame(ox, 374, ow, 75)
    g.text(ox + ow / 2, 464, "Touch points", "tt")
    g.arrow([(510, uy - 10), (ox - 2, uy - 10)])
    g.arrow([(496, uy + 28), (496, 411), (ox - 2, 411)], "ln t")
    return g.svg()


def main():
    il = "imitation-learning/"
    for page, figures in ((il + "separate-encoder.md", (("act", act), ("dp", dp))), (il + "3d-space.md", (("vitac", vitac),)),
                          ("vla.md", (("smolvla", smolvla), ("pi05", pi05))), ("pretraining.md", (("pretrain", pretrain),)),
                          ("world-models.md", (("world", world),))):
        path = PAGES / page
        s = path.read_text()
        for name, fn in figures:
            start, end = f"<!-- arch:{name} -->", f"<!-- /arch:{name} -->"
            pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
            if not pat.search(s):
                raise SystemExit(f"missing markers {start} ... {end} in {path}")
            s = pat.sub(lambda m: start + "\n" + fn() + "\n" + end, s)
        path.write_text(s)
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
