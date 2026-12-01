"""Data loading and noise synthesis.

EuroSAT layout expected (both variants):
    <root>/<ClassName>/<ClassName>_<id>.tif   (EuroSAT-MS, 64x64x13, uint16)
    <root>/<ClassName>/<ClassName>_<id>.jpg   (EuroSAT-RGB, 64x64x3)

Images are used at their NATIVE 64x64 resolution. Up-sampling to 256x256
(as in the original submission) produces artificially smooth images and
inflates PSNR for every method, so it is not done here.
"""
from __future__ import annotations

import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PEAK = 255.0


@dataclass
class Sample:
    name: str
    label: str
    image: np.ndarray  # (H, W) grayscale or (H, W, B) cube, float in [0, 255]


def _stretch(x: np.ndarray, lo=0.5, hi=99.5) -> np.ndarray:
    """Band-wise percentile stretch to [0, 255] (applied to CLEAN data only)."""
    x = np.asarray(x, float)
    if x.ndim == 2:
        x = x[..., None]
    out = np.empty_like(x)
    for k in range(x.shape[-1]):
        a, b = np.percentile(x[..., k], [lo, hi])
        out[..., k] = np.clip((x[..., k] - a) / max(b - a, 1e-9), 0, 1) * PEAK
    return out.squeeze()


def luminance(rgb: np.ndarray) -> np.ndarray:
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def load_eurosat(root: str | Path, classes: list[str] | None = None,
                 per_class: int = 10, kind: str = "gray", seed: int = 0) -> list[Sample]:
    """kind: 'gray' (luminance of RGB), 'ms' (all 13 bands), 'rgb'."""
    root = Path(root)
    rng = np.random.default_rng(seed)
    class_dirs = sorted(d for d in root.iterdir() if d.is_dir())
    if classes:
        class_dirs = [d for d in class_dirs if d.name in classes]
    samples = []
    for d in class_dirs:
        files = sorted([*d.glob("*.tif"), *d.glob("*.jpg"), *d.glob("*.png")])
        if not files:
            continue
        pick = rng.choice(len(files), size=min(per_class, len(files)), replace=False)
        for i in sorted(pick):
            f = files[i]
            arr = _read(f)
            if kind == "ms":
                if arr.ndim != 3 or arr.shape[-1] < 4:
                    raise ValueError(f"{f} is not multispectral")
                img = _stretch(arr)
            else:
                rgb = _rgb_from(arr, f)
                img = _stretch(luminance(rgb)) if kind == "gray" else _stretch(rgb)
            samples.append(Sample(f.stem, d.name, img))
    return samples


def _read(f: Path) -> np.ndarray:
    if f.suffix.lower() == ".tif":
        import tifffile
        a = tifffile.imread(f)
        if a.ndim == 3 and a.shape[0] < a.shape[-1]:  # (B, H, W) -> (H, W, B)
            a = np.moveaxis(a, 0, -1)
        return a.astype(float)
    from skimage.io import imread
    return imread(f).astype(float)


def _rgb_from(arr, f):
    if arr.ndim == 3 and arr.shape[-1] >= 13:   # Sentinel-2 13-band: B4, B3, B2
        return arr[..., [3, 2, 1]]
    if arr.ndim == 3 and arr.shape[-1] >= 3:
        return arr[..., :3]
    raise ValueError(f"cannot get RGB from {f}")


def synthetic_samples(n: int = 6, size: int = 64, bands: int = 0, seed: int = 0) -> list[Sample]:
    """Piecewise-smooth + texture test images (for smoke tests only)."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size] / size
    out = []
    for i in range(n):
        base = 120 + 60 * np.sin(2 * np.pi * (rng.uniform(1, 3) * xx + rng.uniform(1, 3) * yy))
        mask = (xx - rng.uniform(.3, .7)) ** 2 + (yy - rng.uniform(.3, .7)) ** 2 < rng.uniform(.02, .08)
        base = base + 50 * mask
        base[int(size * rng.uniform(.2, .8)), :] = 230  # a "road"
        tex = 15 * np.sin(2 * np.pi * 12 * xx) * np.sin(2 * np.pi * 9 * yy) * (xx > .5)
        img = np.clip(base + tex, 0, 255)
        if bands:
            gains = rng.uniform(0.5, 1.2, bands)
            offs = rng.uniform(-20, 20, bands)
            img = np.clip(img[..., None] * gains + offs, 0, 255)
        out.append(Sample(f"synthetic_{i}", ["A", "B"][i % 2], img))
    return out


def add_awgn(clean: np.ndarray, sigma: float, key: str, seed: int) -> np.ndarray:
    """Additive white Gaussian noise, NOT clipped, reproducible per (key, seed)."""
    s = zlib.crc32(f"{key}|{sigma}|{seed}".encode())
    rng = np.random.default_rng(s)
    return clean + sigma * rng.standard_normal(clean.shape)
