"""Draw the ACT, Diffusion Policy and 3D-ViTac figures on Imitation learning as inline, theme-aware SVG.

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
PointNet++ to 256 features (App. B.4). Standard library only.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAGES = ROOT / "doc/_src/pages/robot-learning/imitation-learning"
CAM, TAC = "/doc/assets/img/il-arch-cam.webp", "/doc/assets/img/il-arch-tac.webp"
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
            self.add('<path class="ah" d="M' + " L".join(f"{x} {y}" for x, y in tri) + ' Z"/>')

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


def main():
    for page, figures in (("separate-encoder.md", (("act", act), ("dp", dp))), ("3d-space.md", (("vitac", vitac),))):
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
