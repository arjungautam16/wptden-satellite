"""FastHyDe (Zhuang & Bioucas-Dias, IEEE JSTARS 2018) for Gaussian noise.

Re-implementation following the authors' MATLAB reference code:
  1. noise whitening with the per-band noise estimate,
  2. signal-subspace identification with HySime (here with the known, whitened
     noise correlation R_n = I),
  3. projection onto the subspace and BM3D denoising of every eigen-image,
     each linearly rescaled to [0, 255] as in the reference code,
  4. back-projection and de-whitening.
"""
from __future__ import annotations

import numpy as np


def hysime_k(y2d: np.ndarray) -> tuple[int, np.ndarray]:
    """HySime subspace for whitened data y2d (B x N) with R_n = I.

    Returns the subspace dimension k and the eigenvectors (B x B, sorted by
    decreasing signal power). A direction e_i is kept if its signal power
    e_i^T R_x e_i exceeds the noise power e_i^T R_n e_i, i.e. if the HySime cost
    -p_i + 2 sigma_i^2 is negative.
    """
    b, n = y2d.shape
    ry = y2d @ y2d.T / n
    rx = ry - np.eye(b)
    w, v = np.linalg.eigh(rx)
    order = np.argsort(w)[::-1]
    v = v[:, order]
    py = np.einsum("ij,jk,ki->i", v.T, ry, v)      # e_i^T R_y e_i
    cost = -py + 2.0                                 # 2 e_i^T R_n e_i with R_n = I
    k = max(int(np.sum(cost < 0)), 1)
    return k, v


def fasthyde(cube: np.ndarray, sigmas: np.ndarray, k: int | None = 10) -> np.ndarray:
    """Denoise an H x W x B cube with per-band noise std ``sigmas``.

    ``k`` is the subspace dimension (default 10; on three test tiles PSNR changed by
    less than 0.2 dB between k=8 and k=13). ``k=None`` uses the HySime estimate,
    which on 64x64 tiles selects only 2-5 dimensions and truncates signal
    (about 3 dB worse).
    """
    import bm3d

    h, w, b = cube.shape
    sig = np.asarray(sigmas, dtype=float).reshape(1, 1, b)
    z = (cube / sig).reshape(-1, b).T                 # B x N, unit-variance noise
    k_hat, e = hysime_k(z)
    k = k_hat if k is None else k
    ek = e[:, :k]
    eig = (ek.T @ z).reshape(k, h, w)                 # eigen-images, noise var = 1
    out = np.empty_like(eig)
    for i in range(k):
        m = eig[i]
        lo, hi = float(m.min()), float(m.max())
        scale = 255.0 / max(hi - lo, 1e-12)
        out[i] = np.asarray(bm3d.bm3d((m - lo) * scale, sigma_psd=scale)) / scale + lo
    rec = (ek @ out.reshape(k, -1)).T.reshape(h, w, b)
    return rec * sig
