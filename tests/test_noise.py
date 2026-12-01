import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wptden.data import synthetic_samples  # noqa: E402
from wptden.metrics import psnr  # noqa: E402
from wptden.noise import add_noise, band_sigmas, gat, inverse_gat  # noqa: E402
from wptden.wavelets import TreeConfig, denoise_multispectral, mad_sigma  # noqa: E402


def test_band_sigmas_mean_and_spread():
    s = band_sigmas(50, 13)
    assert abs(s.mean() - 50) < 1e-9
    assert s.max() / s.min() > 3          # B10 (SNR 50) vs B8 (SNR 174)


def test_band_noise_levels_recovered_by_mad():
    cube = np.full((64, 64, 13), 120.0)
    noisy, info = add_noise(cube, "band", 40, "k", 0)
    est = np.array([mad_sigma(noisy[..., b]) for b in range(13)])
    assert np.allclose(est, info["sigmas"], rtol=0.15)


def test_gat_stabilises_variance():
    rng = np.random.default_rng(0)
    for x in [5.0, 50.0, 200.0]:
        z = 4.0 * rng.poisson(x / 4.0, 200000) + 10.0 * rng.standard_normal(200000)
        assert abs(np.std(gat(z, 4.0, 10.0)) - 1.0) < 0.08


def test_inverse_gat_unbiased_at_moderate_counts():
    rng = np.random.default_rng(1)
    for x in [30.0, 120.0]:
        z = rng.poisson(x, 400000) + 2.0 * rng.standard_normal(400000)
        d = gat(z, 1.0, 2.0)
        # exact-unbiased inverse applied to the MEAN of the transformed data
        assert abs(inverse_gat(np.mean(d), 1.0, 2.0) - x) / x < 0.02


def test_stripe_noise_is_column_correlated():
    img = np.full((64, 64), 100.0)
    noisy, _ = add_noise(img, "stripe", 20, "s", 0)
    col_means = (noisy - img).mean(0)
    # white noise alone: std of column means = 20/sqrt(64) = 2.5;
    # stripes (30 % of columns, offset std 10) add sqrt(0.3)*10 ~ 5.5
    assert np.std(col_means) > 2 * 20 / np.sqrt(64)


def test_destripe_removes_offsets_and_spares_clean_images():
    from wptden.destripe import destripe
    s = synthetic_samples(1, bands=13)[0].image
    y, _ = add_noise(s, "stripe", 30, "d", 0)
    sig = np.array([mad_sigma(y[..., b]) for b in range(13)])
    assert abs(sig.mean() - 30) / 30 < 0.15          # HH-MAD blind to stripes
    cfg = TreeConfig()
    with_ds = psnr(s, denoise_multispectral(destripe(y, sig)[0], cfg, sig))
    without = psnr(s, denoise_multispectral(y, cfg, sig))
    assert with_ds > without + 0.3
    # on stripe-free AWGN the threshold should leave the data almost unchanged
    z, _ = add_noise(s, "awgn", 30, "d", 0)
    assert np.abs(destripe(z, 30.0)[0] - z).mean() < 1.0


def test_whitening_helps_under_band_noise():
    s = synthetic_samples(1, bands=13)[0].image
    y, _ = add_noise(s, "band", 40, "w", 0)
    cfg = TreeConfig()
    white = psnr(s, denoise_multispectral(y, cfg, whiten=True))
    plain = psnr(s, denoise_multispectral(y, cfg, whiten=False))
    assert white > plain
