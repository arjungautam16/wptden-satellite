"""Wavelet / wavelet-packet shrinkage denoisers in one framework.

All transforms use an orthonormal wavelet with ``periodization`` boundary
handling, so the transform is exactly orthogonal: white Gaussian noise of
std ``sigma`` stays white with std ``sigma`` in every subband, and the
squared error is additive over subbands (Parseval). This makes the SURE risk
of each subband an unbiased estimate of its contribution to the image MSE,
which is what the risk-driven basis selection relies on.

The three tree shapes compared in the ablation are special cases:

* ``basis="dwt"``      only low-pass nodes are split (classical DWT)
* ``basis="full"``     every node split to ``level`` (fixed full WPT tree)
* ``basis="entropy"``  Coifman-Wickerhauser best basis (Shannon cost)
* ``basis="sure"``     *proposed*: best basis minimising the SURE estimate
                       of the post-shrinkage MSE (risk-driven basis)

Threshold rules: ``universal`` (VisuShrink), ``sure`` (hybrid SureShrink),
``bayes`` (BayesShrink). Low-pass (all-'a') nodes are never thresholded.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product

import numpy as np
import pywt

MODE = "periodization"
CHILDREN = "ahvd"


# --------------------------------------------------------------------------
# Noise estimation
# --------------------------------------------------------------------------
def mad_sigma(img: np.ndarray, wavelet: str = "db4") -> float:
    """Donoho-Johnstone MAD estimate from the finest diagonal subband."""
    _, (_, _, hh) = pywt.dwt2(np.asarray(img, float), wavelet, mode=MODE)
    return float(np.median(np.abs(hh)) / 0.6745)


# --------------------------------------------------------------------------
# Threshold rules and SURE
# --------------------------------------------------------------------------
def sure_risk(x: np.ndarray, sigma: float, t: float) -> float:
    """Stein's unbiased risk estimate of soft thresholding ``x`` at ``t``.

    Returns the estimated total squared error (same units as x**2).
    """
    a = np.abs(x.ravel()) / sigma
    tt = t / sigma
    n = a.size
    r = n - 2.0 * np.count_nonzero(a <= tt) + np.sum(np.minimum(a, tt) ** 2)
    return float(r * sigma**2)


def sure_min(x: np.ndarray, sigma: float) -> tuple[float, float]:
    """Threshold minimising SURE (including t=0) and its risk."""
    a = np.sort(np.abs(x.ravel()) / sigma)
    n = a.size
    a2 = a**2
    k = np.arange(1, n + 1)
    risk = n - 2.0 * k + np.cumsum(a2) + (n - k) * a2
    i = int(np.argmin(risk))
    if risk[i] < n:
        return float(a[i] * sigma), float(risk[i] * sigma**2)
    return 0.0, float(n * sigma**2)


def rule_threshold(x: np.ndarray, sigma: float, rule: str, n_image: int) -> float:
    n = x.size
    universal = sigma * np.sqrt(2.0 * np.log(max(n_image, 2)))
    if rule == "universal":
        return float(universal)
    if rule == "sure":
        # Hybrid SureShrink (Donoho & Johnstone 1995): universal for sparse bands
        s2 = (np.sum(x**2) / sigma**2 - n) / n
        if s2 <= np.log2(max(n, 2)) ** 1.5 / np.sqrt(n):
            return float(sigma * np.sqrt(2.0 * np.log(max(n, 2))))
        t, _ = sure_min(x, sigma)
        return float(min(t, sigma * np.sqrt(2.0 * np.log(max(n, 2)))))
    if rule == "bayes":
        # BayesShrink (Chang, Yu & Vetterli 2000)
        var_x = max(float(np.mean(x**2)) - sigma**2, 0.0)
        if var_x == 0.0:
            return float(np.max(np.abs(x))) + 1e-12  # pure-noise band: kill
        return float(sigma**2 / np.sqrt(var_x))
    raise ValueError(f"unknown rule {rule!r}")


def shrink(x: np.ndarray, t: float, mode: str = "soft") -> np.ndarray:
    return pywt.threshold(x, t, mode=mode)


# --------------------------------------------------------------------------
# Unified tree denoiser
# --------------------------------------------------------------------------
@dataclass
class TreeConfig:
    wavelet: str = "db4"
    level: int | None = None       # None -> min(4, max allowed)
    rule: str = "bayes"            # universal | sure | bayes
    mode: str = "soft"             # soft | hard
    basis: str = "sure"            # dwt | full | entropy | sure
    cycle_spins: int = 1           # s -> s*s circular shifts (1 = off)
    t_scale: float = 1.0           # multiplier on the rule threshold (self-tuning)


@dataclass
class TreeInfo:
    leaves: list[str] = field(default_factory=list)
    div: float = 0.0   # divergence (trace of Jacobian) of the denoiser, for SURE

    @property
    def n_leaves(self) -> int:
        return len(self.leaves)

    @property
    def mean_depth(self) -> float:
        return float(np.mean([len(p) for p in self.leaves])) if self.leaves else 0.0


def _max_level(shape, wavelet) -> int:
    w = pywt.Wavelet(wavelet)
    return min(pywt.dwt_max_level(s, w.dec_len) for s in shape)


def _is_lowpass(path: str) -> bool:
    return set(path) <= {"a"}


def _entropy_cost(x: np.ndarray) -> float:
    e = x.ravel() ** 2
    e = e[e > 0]
    return float(-np.sum(e * np.log(e)))


def _leaf_cost(x, sigma, cfg, n_image):
    if cfg.basis == "entropy":
        return _entropy_cost(x)
    t = cfg.t_scale * rule_threshold(x, sigma, cfg.rule, n_image)
    return sure_risk(x, sigma, t)


def _select(wp, path, sigma, cfg, maxlevel, n_image, leaves) -> float:
    """Bottom-up best-basis search. Appends chosen leaves; returns cost."""
    level = len(path)
    lowpass = _is_lowpass(path)

    if level == maxlevel:
        leaves.append(path)
        return 0.0 if lowpass else _leaf_cost(wp[path].data, sigma, cfg, n_image)

    must_split = lowpass or cfg.basis == "full"
    must_stop = (not lowpass) and cfg.basis == "dwt"

    if must_stop:
        leaves.append(path)
        return _leaf_cost(wp[path].data, sigma, cfg, n_image)

    child_leaves: list[str] = []
    split_cost = sum(
        _select(wp, path + c, sigma, cfg, maxlevel, n_image, child_leaves) for c in CHILDREN
    )
    if must_split:
        leaves.extend(child_leaves)
        return split_cost

    leaf_cost = _leaf_cost(wp[path].data, sigma, cfg, n_image)
    if leaf_cost <= split_cost:
        leaves.append(path)
        return leaf_cost
    leaves.extend(child_leaves)
    return split_cost


def _denoise_once(img: np.ndarray, sigma: float, cfg: TreeConfig) -> tuple[np.ndarray, TreeInfo]:
    maxlevel = cfg.level or min(4, _max_level(img.shape, cfg.wavelet))
    maxlevel = min(maxlevel, _max_level(img.shape, cfg.wavelet))
    wp = pywt.WaveletPacket2D(img, cfg.wavelet, mode=MODE, maxlevel=maxlevel)
    leaves: list[str] = []
    # Root is low-pass: always split.
    for c in CHILDREN:
        _select(wp, c, sigma, cfg, maxlevel, img.size, leaves)

    out = pywt.WaveletPacket2D(None, cfg.wavelet, mode=MODE, maxlevel=maxlevel)
    div = 0.0
    for p in leaves:
        x = wp[p].data
        if _is_lowpass(p):
            out[p] = x
            div += x.size                       # identity on kept low-pass
        else:
            t = cfg.t_scale * rule_threshold(x, sigma, cfg.rule, img.size)
            out[p] = shrink(x, t, cfg.mode)
            keep = np.abs(x) > t
            div += np.count_nonzero(keep)            # d(soft/hard)/dx = 1 above t
            if cfg.rule == "bayes" and cfg.mode == "soft" and keep.any():
                # BayesShrink t depends on x: t = s*sigma^2 / sqrt(v), v = mean(x^2) - sigma^2.
                # dt/dx_i = -s*sigma^2 x_i / (n v^1.5); soft-threshold chain rule adds
                # -sum_{|x_i|>t} sign(x_i) dt/dx_i = s*sigma^2 sum|x_i| / (n v^1.5).
                v = float(np.mean(x ** 2)) - sigma ** 2
                if v > 0:
                    div += cfg.t_scale * sigma ** 2 * float(np.sum(np.abs(x[keep]))) / (x.size * v ** 1.5)
    rec = out.reconstruct(update=False)
    return rec[: img.shape[0], : img.shape[1]], TreeInfo(sorted(leaves), float(div))


def denoise_tree(img: np.ndarray, sigma: float | None = None,
                 cfg: TreeConfig | None = None) -> tuple[np.ndarray, TreeInfo]:
    """Denoise a 2-D image. ``sigma=None`` -> blind MAD estimate."""
    cfg = cfg or TreeConfig()
    img = np.asarray(img, float)
    if sigma is None:
        sigma = mad_sigma(img, cfg.wavelet)
    s = max(1, int(cfg.cycle_spins))
    if s == 1:
        return _denoise_once(img, sigma, cfg)
    # Translation-invariant denoising by circular cycle spinning
    # (Coifman & Donoho 1995): average over s*s shifts.
    acc = np.zeros_like(img)
    info, div = None, 0.0
    for dy, dx in product(range(s), range(s)):
        y, inf = _denoise_once(np.roll(img, (dy, dx), axis=(0, 1)), sigma, cfg)
        acc += np.roll(y, (-dy, -dx), axis=(0, 1))
        info = info or inf
        div += inf.div                 # shifts are permutations: traces average
    info.div = div / (s * s)
    return acc / (s * s), info


# --------------------------------------------------------------------------
# Multispectral: noise-whitened PCA + per-component tree denoising
# --------------------------------------------------------------------------
def denoise_multispectral(cube: np.ndarray, cfg: TreeConfig | None = None,
                          sigmas: np.ndarray | None = None,
                          use_pca: bool = True, whiten: bool = True,
                          return_risk: bool = False):
    """Denoise an (H, W, B) cube.

    Each band is scaled by its noise std (estimated by MAD unless given), so
    the noise is white with unit variance across bands. An orthogonal PCA
    rotation then concentrates the signal into a few components while the
    noise stays i.i.d. N(0, 1) in every component; each component is denoised
    with the 2-D tree denoiser at sigma = 1 and the rotation is undone.
    ``return_risk=True`` also returns the whole-pipeline SURE estimate of the
    total squared error (see ``pipeline_sure``); requires whitening.
    ``use_pca=False`` gives the band-by-band ablation. ``whiten=False`` gives
    plain PCA + wavelet shrinkage (Chen & Qian 2011 style): no noise
    normalisation; each component's sigma is estimated by MAD.
    """
    cfg = cfg or TreeConfig()
    cube = np.asarray(cube, float)
    h, w, b = cube.shape
    if sigmas is None:
        sigmas = np.array([mad_sigma(cube[..., k], cfg.wavelet) for k in range(b)])
    sigmas = np.maximum(np.asarray(sigmas, float), 1e-8)

    if not use_pca:
        outs = [denoise_tree(cube[..., k], sigmas[k], cfg) for k in range(b)]
        est = np.stack([o[0] for o in outs], -1)
        if return_risk:      # band-wise: divergence of band k is its own trace
            div_w = float(sum(sigmas[k] ** 2 * outs[k][1].div for k in range(b)))
            return est, _sure_total(cube, est, sigmas, div_w)
        return est

    if not whiten:
        sigmas = np.ones(b)
    mean = cube.reshape(-1, b).mean(0)
    z = (cube.reshape(-1, b) - mean) / sigmas
    cov = z.T @ z / z.shape[0]
    evals, vecs = np.linalg.eigh(cov)
    vecs = vecs[:, np.argsort(evals)[::-1]]
    pcs = (z @ vecs).reshape(h, w, b)
    comp_sigma = 1.0 if whiten else None  # None -> blind MAD per component
    outs = [denoise_tree(pcs[..., k], comp_sigma, cfg) for k in range(b)]
    den = np.stack([o[0] for o in outs], -1)
    z_hat = den.reshape(-1, b) @ vecs.T
    est = (z_hat * sigmas + mean).reshape(h, w, b)
    if not return_risk:
        return est
    if not whiten:
        raise ValueError("pipeline SURE needs whiten=True (known per-component noise)")
    # Divergence of the whole map y -> est, weighted by the band noise variances:
    #   sum_b sigma_b^2 * sum_k V_bk^2 * div_k   (the diagonal scalings cancel;
    #   V orthogonal; div_k = trace of component denoiser k). See pipeline_sure.
    div_k = np.array([o[1].div for o in outs])
    div_w = float(np.sum(sigmas ** 2 * ((vecs ** 2) @ div_k)))
    return est, _sure_total(cube, est, sigmas, div_w)


def _sure_total(y: np.ndarray, est: np.ndarray, sigmas: np.ndarray, div_w: float) -> float:
    """SURE for heteroscedastic Gaussian noise (independent entries):
    E||est - x||^2  ~=  ||est - y||^2 - N * sum_b sigma_b^2 + 2 * div_w."""
    n_pix = y.shape[0] * y.shape[1]
    return float(np.sum((est - y) ** 2) - n_pix * np.sum(sigmas ** 2) + 2.0 * div_w)


def pipeline_sure_psnr(risk: float, shape, peak: float = 255.0) -> float:
    """Convert a total-squared-error estimate into a predicted PSNR (dB)."""
    mse = max(risk / float(np.prod(shape)), 1e-12)
    return float(10.0 * np.log10(peak ** 2 / mse))
