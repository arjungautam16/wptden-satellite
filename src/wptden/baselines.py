"""Baseline denoisers. Every function: (noisy, sigma) -> estimate.

Images are float arrays on a 0-255 scale; ``sigma`` is on the same scale.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage, signal


def median5(y, sigma):
    return ndimage.median_filter(y, size=5, mode="reflect")


def wiener5(y, sigma):
    return signal.wiener(y, (5, 5), noise=sigma**2)


def bm3d_(y, sigma):
    import bm3d
    return np.asarray(bm3d.bm3d(y, sigma_psd=sigma))


def nlm(y, sigma):
    from skimage.restoration import denoise_nl_means
    s = sigma / 255.0
    return denoise_nl_means(y / 255.0, h=0.8 * s, sigma=s, patch_size=5,
                            patch_distance=6, fast_mode=True) * 255.0


def skimage_bayes(y, sigma):
    """Reference BayesShrink (DWT) from scikit-image, as an implementation check."""
    from skimage.restoration import denoise_wavelet
    return denoise_wavelet(y / 255.0, sigma=sigma / 255.0, wavelet="db4",
                           mode="soft", method="BayesShrink",
                           rescale_sigma=True) * 255.0


BASELINES = {
    "Median5x5": median5,
    "Wiener5x5": wiener5,
    "NLM": nlm,
    "BM3D": bm3d_,
    "skimage-BayesShrink": skimage_bayes,
}
