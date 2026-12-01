"""Stripe-aware pre-correction for push-broom imagery.

Model per band:  y[i, j] = x[i, j] + c[j] + n[i, j],  n ~ N(0, sigma^2)
(c = column/detector offset, constant along the column).

Estimator
---------
1. Horizontal high-pass  h = y - median_{width}(y along the row).  Natural
   scene structure is largely removed; a column offset survives intact.
2. Column statistic  c_hat[j] = median_i h[i, j]  (robust to vertical edges
   that do not span the whole column).
3. Noise-calibrated hard threshold tau = k * 1.2533 * 1.1 * sigma / sqrt(rows)
   (k = 2.5), derived for i.i.d. residuals. The median-filter residual has a
   point mass at zero, so the measured null std of c_hat is ~5x smaller
   (0.033 sigma for 64 rows): tau is conservative - clean columns are left
   untouched, weak stripes are not corrected.
4. Subtract c_hat - mean(c_hat) (band mean preserved).

sigma comes from the finest diagonal (HH) wavelet band, which is blind to
column offsets (they are constant vertically), so the same MAD estimate used
by every denoiser stays valid on striped data.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import median_filter

from .wavelets import mad_sigma


def column_offsets(band: np.ndarray, sigma: float | None = None, width: int = 5,
                   k: float = 2.5) -> np.ndarray:
    band = np.asarray(band, dtype=np.float64)
    if sigma is None:
        sigma = mad_sigma(band)
    hp = band - median_filter(band, size=(1, width), mode="reflect")
    c = np.median(hp, axis=0)
    tau = k * 1.2533 * 1.1 * sigma / np.sqrt(band.shape[0])
    c = np.where(np.abs(c) > tau, c, 0.0)
    return c - c.mean()


def destripe(img: np.ndarray, sigmas=None, width: int = 5, k: float = 2.5):
    """Remove column offsets from a (H, W) band or (H, W, B) cube.
    Returns (corrected, offsets) with offsets shaped (W,) or (W, B)."""
    img = np.asarray(img, dtype=np.float64)
    if img.ndim == 2:
        c = column_offsets(img, sigmas, width, k)
        return img - c[None, :], c
    b = img.shape[-1]
    sig = [None] * b if sigmas is None else np.broadcast_to(np.asarray(sigmas, float), (b,))
    cs = np.stack([column_offsets(img[..., i], sig[i], width, k) for i in range(b)], -1)
    return img - cs[None, :, :], cs
