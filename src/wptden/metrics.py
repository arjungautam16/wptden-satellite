"""Image-quality metrics and paired statistics."""
from __future__ import annotations

import numpy as np
from scipy import ndimage, stats

PEAK = 255.0


def psnr(ref, est, peak=PEAK):
    mse = np.mean((np.asarray(ref, float) - np.asarray(est, float)) ** 2)
    return float(10 * np.log10(peak**2 / max(mse, 1e-12)))


def ssim(ref, est, peak=PEAK):
    from skimage.metrics import structural_similarity
    # Wang et al. (2004) settings
    return float(structural_similarity(ref, est, data_range=peak, gaussian_weights=True,
                                       sigma=1.5, use_sample_covariance=False))


def _sobel_mag(x):
    return np.hypot(ndimage.sobel(x, 0, mode="reflect"), ndimage.sobel(x, 1, mode="reflect"))


def epi(ref, est):
    """Edge preservation index: correlation of Sobel gradient magnitudes."""
    g, gh = _sobel_mag(ref).ravel(), _sobel_mag(est).ravel()
    g, gh = g - g.mean(), gh - gh.mean()
    return float(np.sum(g * gh) / (np.sqrt(np.sum(g**2) * np.sum(gh**2)) + 1e-12))


def sam_deg(ref_cube, est_cube):
    """Mean spectral angle (degrees) between (H, W, B) cubes."""
    a = ref_cube.reshape(-1, ref_cube.shape[-1])
    b = est_cube.reshape(-1, est_cube.shape[-1])
    cos = np.sum(a * b, 1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-12)
    return float(np.degrees(np.mean(np.arccos(np.clip(cos, -1, 1)))))


def all_metrics(ref, est):
    est = np.clip(est, 0, PEAK)
    return {"psnr": psnr(ref, est), "ssim": ssim(ref, est), "epi": epi(ref, est)}


# --------------------------------------------------------------------------
# Paired statistics (one value per source image, noise seeds averaged first)
# --------------------------------------------------------------------------
def paired_test(a, b, n_boot=10000, seed=0):
    """a, b: per-image scores for method A and B. Returns dict.

    Effect size is Cohen's d_z = mean(diff) / sd(diff), the correct
    standardiser for paired designs.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a - b
    t, p = stats.ttest_rel(a, b)
    try:
        w_p = stats.wilcoxon(d).pvalue
    except ValueError:
        w_p = np.nan
    rng = np.random.default_rng(seed)
    boots = rng.choice(d, size=(n_boot, d.size), replace=True).mean(1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"mean_diff": float(d.mean()), "ci_lo": float(lo), "ci_hi": float(hi),
            "t": float(t), "p_t": float(p), "p_wilcoxon": float(w_p),
            "d_z": float(d.mean() / (d.std(ddof=1) + 1e-12)), "n": int(d.size)}


def holm(pvals):
    """Holm-Bonferroni adjusted p-values."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = p.size
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(running, 1.0)
    return adj
