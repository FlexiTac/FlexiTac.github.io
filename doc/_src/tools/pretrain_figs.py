"""Pictures for the Pretraining page: real frames, and what Touch in the Wild's released encoder rebuilds from them.

    python pretrain_figs.py CHECKPOINT DATASET_DIR [PACKAGES_DIR]

CHECKPOINT   pretrain_mae.pth from huggingface.co/xinyue-zhu/pretrained_mae (loaded with weights_only=True)
DATASET_DIR  holds campus/, library/ and hardware_store/, each with its dataset.zarr.zip, from in_the_wild_data/ of
             huggingface.co/datasets/binghaohuang-robot/touch_in_the_wild-dataset
PACKAGES_DIR optional folder with timm and imagecodecs, if the Python environment lacks them

Needs torch, timm, imagecodecs, numpy, matplotlib and Pillow. The network below is written from the paper and from
pretrain_mae/pretrain_mae_model.py at 2a94626, with the same parameter names, so load_state_dict(strict=True) proves
that it is the same network. Writes doc/assets/img/pretrain-*.webp and updates their version tags in pretraining.md. The
page's figure (il_arch_svg.py, pretrain()) uses cam, hidden, rebuilt and real, so run that script afterwards.

The examples come from recordings the encoder never trained on. All public recordings are in its dataset, but training
keeps a tenth out: get_val_mask(2727, 0.1, seed=42) in umi_pretrain_mae.py. That split gives 4,114 batches per epoch, as
the checkpoint's step counter says, and the error on the recordings it names is about four times higher. They are, by
position in each small set: campus 14 30 37, kitchen 17 29 36 44, library 1 3 6 8 10 21, hardware_store 16 27 32 46 49
88 95 106 119 153 160 163, lawn none.
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

if len(sys.argv) > 3:
    sys.path.insert(0, sys.argv[3])
import imagecodecs
import matplotlib
import numpy as np
import timm
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

IMG = Path(__file__).resolve().parents[2] / "assets/img"
PAGE = Path(__file__).resolve().parents[1] / "pages/robot-learning/pretraining.md"
VIRIDIS = matplotlib.colormaps["viridis"](np.arange(256))[:, :3]
HIDDEN = 34                                 # of 48 patches, 71%: the middle of the 60-80% used in training
# name, dataset, frame, seed of the hidden patches. The first one is the example in the architecture figure. One of the best, a typical
# and a poor result: of the 974 unseen frames with contact, 4%, 47% and 74% have a lower error relative to a blank map.
EXAMPLES = [("", "campus", 5016, 17), ("2", "library", 1427, 11), ("3", "hardware_store", 43540, 0)]


class CNN(nn.Module):
    def __init__(self, d=768):
        super().__init__()
        self.conv1, self.bn1 = nn.Conv2d(3, 16, 3, 2, 1), nn.BatchNorm2d(16)
        self.conv2, self.bn2 = nn.Conv2d(16, 32, 3, 2, 1), nn.BatchNorm2d(32)
        self.conv3, self.bn3 = nn.Conv2d(32, 64, 3, 2, 1), nn.BatchNorm2d(64)
        self.fc = nn.Linear(64, d)

    def forward(self, x):
        for conv, bn in ((self.conv1, self.bn1), (self.conv2, self.bn2), (self.conv3, self.bn3)):
            x = F.relu(bn(conv(x)))
        return self.fc(x.mean((2, 3)))


class CrossAttention(nn.Module):
    def __init__(self, d=768, heads=8):
        super().__init__()
        self.attn_t2i = nn.MultiheadAttention(d, heads, batch_first=True)
        self.attn_i2t = nn.MultiheadAttention(d, heads, batch_first=True)
        self.ln_tact, self.ln_img = nn.LayerNorm(d), nn.LayerNorm(d)

    def forward(self, image, touch):        # one token each
        touch = self.ln_tact(touch + self.attn_t2i(touch, image, image, need_weights=False)[0])
        image = self.ln_img(image + self.attn_i2t(image, touch, touch, need_weights=False)[0])
        return image, touch


class MAE(nn.Module):
    def __init__(self, d=768):
        super().__init__()
        self.clip_encoder = timm.create_model("vit_base_patch16_clip_224.openai", pretrained=False, global_pool="", num_classes=0)
        self.cnn, self.cross_attn = CNN(d), CrossAttention(d)
        self.mask_token = nn.Parameter(torch.zeros(1, 3, 4, 4))
        self.pos_embed = nn.Embedding(196, d)
        self.decoder = nn.Sequential(nn.Linear(2 * d, d), nn.ReLU(), nn.Dropout(0.1), nn.Linear(d, 24 * 32))

    def forward(self, image, touch, hidden):
        colour = torch.tensor(VIRIDIS, dtype=torch.float32)[(touch.clamp(0, 1) * 255).long()].permute(0, 3, 1, 2)
        big = hidden.view(1, 1, 6, 8).repeat_interleave(4, 2).repeat_interleave(4, 3)
        colour = torch.where(big, self.mask_token.repeat(1, 1, 6, 8), colour)
        i, t = self.cross_attn(self.clip_encoder(image)[:, :1], self.cnn(colour)[:, None])
        return torch.sigmoid(self.decoder(torch.cat([t[:, 0], i[:, 0]], 1))).view(24, 32)


def frame(path, i):
    """One camera image and its touch map, both fingers stacked: left above right."""
    z = zipfile.ZipFile(path)
    a = json.loads(z.read("data/camera0_tactile/.zarray"))
    n = a["chunks"][0]
    t = np.frombuffer(z.read(f"data/camera0_tactile/{i // n}.0.0"), a["dtype"]).reshape(-1, 12, 64)[i % n]
    rgb = imagecodecs.jpegxl_decode(z.read(f"data/camera0_rgb/{i}.0.0.0")).reshape(224, 224, 3)
    return rgb, np.concatenate([t[:, :32], t[:, 32:]]).clip(0, 1)


def picture(m, hidden=None, k=8):
    """A touch map at k pixels per cell. Hidden patches are gray, so that they can't be mistaken for 'no contact'."""
    a = (VIRIDIS[(m * 255).astype(int)] * 255).astype(np.uint8).repeat(k, 0).repeat(k, 1)
    if hidden is not None:
        for p in np.flatnonzero(hidden):
            y, x, s = p // 8 * 4 * k, p % 8 * 4 * k, 4 * k
            a[y:y + s, x:x + s] = (139, 148, 163)
            a[y:y + s, x:x + s][[0, -1], :] = a[y:y + s, x:x + s][:, [0, -1]] = (170, 178, 191)
    return Image.fromarray(a)


def main():
    ck = torch.load(sys.argv[1], map_location="cpu", weights_only=True)
    net = MAE()
    net.load_state_dict({k.removeprefix("module."): v for k, v in ck["ema_state_dict"].items() if k != "n_averaged"}, strict=True)
    net.eval()
    for name, data, i, seed in EXAMPLES:
        rgb, touch = frame(Path(sys.argv[2]) / data / "dataset.zarr.zip", i)
        hidden = torch.zeros(48, dtype=torch.bool)
        hidden[torch.randperm(48, generator=torch.Generator().manual_seed(seed))[:HIDDEN]] = True
        with torch.no_grad():
            out = net(torch.tensor(rgb.copy()).permute(2, 0, 1)[None].float() / 255, torch.tensor(touch)[None], hidden).numpy()
        big = hidden.view(6, 8).repeat_interleave(4, 0).repeat_interleave(4, 1).numpy()
        print(f"{data} {i}: mean squared error on the hidden cells {((out - touch) ** 2)[big].mean():.4f}")
        Image.fromarray(rgb).save(IMG / f"pretrain-cam{name}.webp", quality=88, method=6)
        for key, im in (("hidden", picture(touch, hidden.numpy())), ("rebuilt", picture(out)), ("real", picture(touch))):
            im.save(IMG / f"pretrain-{key}{name}.webp", lossless=True, method=6)
    # a new version tag for every changed picture, so that browsers don't show a cached one
    tag = lambda m: f"{m[1]}?v={hashlib.sha1((IMG / m[2]).read_bytes()).hexdigest()[:8]}"
    PAGE.write_text(re.sub(r"(/doc/assets/img/(pretrain-\w+\.webp))(?:\?v=\w+)?", tag, PAGE.read_text()))


if __name__ == "__main__":
    main()
