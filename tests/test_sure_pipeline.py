import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wptden.data import synthetic_samples  # noqa: E402
from wptden.noise import add_noise  # noqa: E402
from wptden.wavelets import (TreeConfig, denoise_multispectral, denoise_tree,  # noqa: E402
                             pipeline_sure_psnr)


def _psnr(x, e):
    return 10 * np.log10(255 ** 2 / np.mean((x - e) ** 2))


def test_divergence_of_identity_lowpass_and_killed_bands():
    img = np.zeros((32, 32))
    _, info = denoise_tree(img, 1.0, TreeConfig(basis="dwt"))
    assert 0 < info.div < img.size          # some coefficients kept (low-pass), not all


def test_pipeline_sure_matches_true_error_fixed_tree():
    """Known sigma + fixed tree: predicted PSNR within 0.5 dB of the truth."""
    s = synthetic_samples(1, bands=13)[0].image
    errs = []
    for seed in range(3):
        y, info = add_noise(s, "band", 30, "t", seed)
        est, risk = denoise_multispectral(y, TreeConfig(basis="full"), info["sigmas"], return_risk=True)
        errs.append(pipeline_sure_psnr(risk, y.shape) - _psnr(s, est))
    assert abs(np.mean(errs)) < 0.5


def test_bandwise_risk_matches_true_error():
    s = synthetic_samples(1, bands=13)[0].image
    y, _ = add_noise(s, "awgn", 25, "u", 0)
    est, risk = denoise_multispectral(y, TreeConfig(basis="dwt"), np.full(13, 25.0),
                                      use_pca=False, return_risk=True)
    assert abs(pipeline_sure_psnr(risk, y.shape) - _psnr(s, est)) < 0.5
