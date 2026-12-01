"""Pretrained deep Gaussian denoisers (CPU) from the KAIR model zoo.

DnCNN (Zhang et al., IEEE TIP 2017) blind grayscale model and FFDNet
(Zhang et al., IEEE TIP 2018) grayscale model with a noise-level map.
Networks are rebuilt directly from the checkpoint's layer shapes, so no
KAIR code is needed. Checkpoints are loaded with ``weights_only=True``.

Weights: https://github.com/cszn/KAIR/releases/tag/v1.0
    dncnn_gray_blind.pth, ffdnet_gray.pth   ->   models/
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

MODELS = Path(__file__).resolve().parents[2] / "models"
URLS = {
    "dncnn_gray_blind.pth": "https://github.com/cszn/KAIR/releases/download/v1.0/dncnn_gray_blind.pth",
    "ffdnet_gray.pth": "https://github.com/cszn/KAIR/releases/download/v1.0/ffdnet_gray.pth",
}


def _build(state):
    import torch.nn as nn
    idx = sorted({int(k.split(".")[1]) for k in state if k.startswith("model.")})
    layers = []
    for n, i in enumerate(idx):
        w = state[f"model.{i}.weight"]
        conv = nn.Conv2d(w.shape[1], w.shape[0], w.shape[2], padding=w.shape[2] // 2,
                         bias=f"model.{i}.bias" in state)
        conv.weight.data.copy_(w)
        if conv.bias is not None:
            conv.bias.data.copy_(state[f"model.{i}.bias"])
        layers.append(conv)
        if n < len(idx) - 1:
            layers.append(nn.ReLU(inplace=True))
    return nn.Sequential(*layers).eval()


@lru_cache(maxsize=None)
def _net(name):
    import torch
    torch.set_num_threads(1)
    path = MODELS / name
    if not path.exists():
        raise FileNotFoundError(f"{path} missing; download from {URLS[name]}")
    state = torch.load(path, map_location="cpu", weights_only=True)
    return _build(state)


def dncnn(y: np.ndarray, sigma: float) -> np.ndarray:
    """Blind DnCNN (residual learning). y on 0-255 scale; sigma unused."""
    import torch
    x = torch.from_numpy((y / 255.0).astype(np.float32))[None, None]
    with torch.no_grad():
        out = x - _net("dncnn_gray_blind.pth")(x)
    return out[0, 0].numpy().astype(float) * 255.0


def ffdnet(y: np.ndarray, sigma: float) -> np.ndarray:
    """FFDNet with a uniform noise-level map (sigma on 0-255 scale)."""
    import torch
    import torch.nn.functional as F
    h, w = y.shape
    x = torch.from_numpy((y / 255.0).astype(np.float32))[None, None]
    x = F.pad(x, (0, w % 2, 0, h % 2), mode="replicate")
    d = F.pixel_unshuffle(x, 2)
    m = torch.full((1, 1, d.shape[2], d.shape[3]), float(sigma) / 255.0)
    with torch.no_grad():
        out = F.pixel_shuffle(_net("ffdnet_gray.pth")(torch.cat([d, m], 1)), 2)
    return out[0, 0, :h, :w].numpy().astype(float) * 255.0


DEEP = {"DnCNN-blind": dncnn, "FFDNet": ffdnet}
