"""Noise models and the variance-stabilising transform.

Noise models (all on the 0-255 scale, never clipped):

* ``awgn``      i.i.d. Gaussian, same sigma in every band (classic benchmark)
* ``band``      Gaussian with a different sigma per band, proportional to
                1 / SNR_b of the Sentinel-2 MSI reference radiance spec
                (sigma = mean over bands, so levels stay comparable to awgn)
* ``pg``        Poisson-Gaussian (signal-dependent photon noise + read noise):
                z = alpha * Poisson(x / alpha) + N(0, sigma_r^2)
* ``stripe``    awgn + column (detector) offsets, as from pushbroom
                calibration residuals; robustness test only, the white-noise
                model is violated on purpose

Poisson-Gaussian data are handled with the generalised Anscombe transform
(GAT), which makes the noise approximately N(0, 1); any Gaussian denoiser is
applied at sigma = 1 and the result is mapped back with the closed-form
approximation of the exact unbiased inverse (Makitalo & Foi 2011, 2013).
"""
from __future__ import annotations

import zlib

import numpy as np

# Sentinel-2 MSI required SNR at reference radiance, bands B1..B12 incl. B8A,
# order: B1 B2 B3 B4 B5 B6 B7 B8 B8A B9 B10 B11 B12 (EuroSAT-MS band order).
# Source: ESA Sentinel-2 User Handbook, radiometric requirements table.
# VERIFY against the handbook before citing exact values in the paper.
S2_SNR_REF = np.array([129, 154, 168, 142, 117, 89, 105, 174, 72, 114, 50, 100, 100], float)


def _rng(key: str, tag: str, level, seed: int) -> np.random.Generator:
    return np.random.default_rng(zlib.crc32(f"{key}|{tag}|{level}|{seed}".encode()))


def band_sigmas(sigma_mean: float, n_bands: int) -> np.ndarray:
    """Per-band sigma proportional to 1/SNR, with mean equal to sigma_mean."""
    inv = 1.0 / S2_SNR_REF[:n_bands] if n_bands <= len(S2_SNR_REF) else np.ones(n_bands)
    return sigma_mean * inv / inv.mean()


def add_noise(clean: np.ndarray, model: str, level, key: str, seed: int) -> tuple[np.ndarray, dict]:
    """Return (noisy, info). ``level`` meaning depends on the model:

    awgn/band/stripe: sigma (mean sigma for 'band')
    pg: (alpha, sigma_r)
    """
    rng = _rng(key, model, level, seed)
    x = np.asarray(clean, float)
    if model == "awgn":
        return x + level * rng.standard_normal(x.shape), {"sigma": float(level)}
    if model == "band":
        if x.ndim != 3:
            raise ValueError("'band' noise needs an (H, W, B) cube")
        s = band_sigmas(level, x.shape[-1])
        return x + s * rng.standard_normal(x.shape), {"sigma": float(level), "sigmas": s}
    if model == "pg":
        alpha, sigma_r = level
        z = alpha * rng.poisson(np.maximum(x, 0) / alpha) + sigma_r * rng.standard_normal(x.shape)
        return z, {"alpha": alpha, "sigma_r": sigma_r}
    if model == "stripe":
        noisy = x + level * rng.standard_normal(x.shape)
        cols = x.shape[1]
        nb = x.shape[2] if x.ndim == 3 else 1
        mask = rng.random((cols, nb)) < 0.3                  # 30 % of detector columns
        off = rng.normal(0, 0.5 * level, (cols, nb)) * mask  # offset std = sigma / 2
        off = off if x.ndim == 3 else off[:, 0]
        return noisy + off[None, ...], {"sigma": float(level)}
    raise ValueError(f"unknown noise model {model!r}")


# --------------------------------------------------------------------------
# Generalised Anscombe transform
# --------------------------------------------------------------------------
def gat(z: np.ndarray, alpha: float, sigma_r: float) -> np.ndarray:
    """Forward GAT: output noise is approximately N(0, 1)."""
    zt = z / alpha
    s = sigma_r / alpha
    return 2.0 * np.sqrt(np.maximum(zt + 3.0 / 8.0 + s**2, 0.0))


def inverse_gat(d: np.ndarray, alpha: float, sigma_r: float) -> np.ndarray:
    """Closed-form approximation of the exact unbiased inverse.

    Uses the Anscombe exact-unbiased-inverse closed form (Makitalo & Foi 2011)
    and subtracts the read-noise term; accurate except at very low counts.
    """
    d = np.maximum(np.asarray(d, float), 1e-3)
    c = np.sqrt(1.5)
    inv = 0.25 * d**2 + 0.25 * c / d - 11.0 / 8.0 / d**2 + 5.0 / 8.0 * c / d**3 - 1.0 / 8.0
    s = sigma_r / alpha
    return alpha * np.maximum(inv - s**2, 0.0)
