import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wptden.baselines import median5  # noqa: E402
from wptden.data import add_awgn, synthetic_samples  # noqa: E402
from wptden.metrics import psnr  # noqa: E402
from wptden.wavelets import (TreeConfig, denoise_multispectral, denoise_tree,  # noqa: E402
                             mad_sigma, sure_risk)


@pytest.fixture(scope="module")
def img():
    return synthetic_samples(1)[0].image


def test_perfect_reconstruction_without_threshold(img):
    # threshold 0 (hard mode keeps everything) -> exact reconstruction
    for basis in ["dwt", "full", "sure"]:
        cfg = TreeConfig(basis=basis, rule="bayes", mode="hard")
        y, _ = denoise_tree(img, sigma=1e-9, cfg=cfg)
        assert np.allclose(y, img, atol=1e-6), basis


def test_mad_sigma_close(img):
    y = add_awgn(img, 25, "t", 0)
    assert abs(mad_sigma(y) - 25) < 4


def test_sure_unbiased():
    rng = np.random.default_rng(0)
    x = rng.laplace(0, 20, 20000)
    y = x + 10 * rng.standard_normal(x.size)
    t = 15.0
    true = np.sum((np.sign(y) * np.maximum(np.abs(y) - t, 0) - x) ** 2)
    assert abs(sure_risk(y, 10, t) - true) / true < 0.05


@pytest.mark.parametrize("basis", ["dwt", "full", "entropy", "sure"])
@pytest.mark.parametrize("rule", ["universal", "sure", "bayes"])
def test_improves_psnr(img, basis, rule):
    y = add_awgn(img, 25, "t", 0)
    den, info = denoise_tree(y, None, TreeConfig(basis=basis, rule=rule))
    assert psnr(img, den) > psnr(img, y)
    assert info.n_leaves > 0


def test_median_physical_limit():
    """5x5 median on a FLAT image at sigma=75 cannot exceed ~23 dB.

    The original submission reported 28.18 dB here, which this bound rules out.
    """
    flat = np.full((64, 64), 128.0)
    y = add_awgn(flat, 75, "flat", 0)
    assert psnr(flat, median5(y, 75)) < 23.5


def test_multispectral_pca_helps():
    s = synthetic_samples(1, bands=13)[0].image
    y = add_awgn(s, 50, "ms", 0)
    cfg = TreeConfig()
    a = psnr(s, denoise_multispectral(y, cfg, use_pca=True))
    b = psnr(s, denoise_multispectral(y, cfg, use_pca=False))
    assert a > b
