"""Real Sentinel-2 experiment on native-resolution crops.

Stage 1 (``fetch``): for each site, take the least cloudy Sentinel-2 L2A scene of
2023 from the public Element84 Earth Search catalogue (AWS open data, no account
needed) and read a 5.12 x 5.12 km window of the ten 10 m / 20 m bands. The 10 m bands
(B2, B3, B4, B8) are block-averaged 2x2 to the 20 m grid, so no band is up-sampled.
The window is split into four 128 x 128 crops; crops with no-data pixels are dropped.
Raw L2A digital numbers are stored in ``results/real_s2_crops.npz``.

Stage 2 (``run``): every crop is percentile-stretched to [0, 255] (as for EuroSAT),
noise is added (band-dependent Gaussian with the Sentinel-2 SNR profile of these ten
bands, or stripe noise) and all methods are run. For the proposed method the
whole-pipeline SURE with the true noise level is also recorded (pred_psnr).
"""
from __future__ import annotations

import argparse
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

SITES = {   # name: (lon, lat) -- diverse land cover, all away from the coast unless noted
    "kathmandu_urban": (85.32, 27.70), "netherlands_crops": (5.00, 52.60),
    "amazon_forest": (-62.00, -3.50), "iowa_crops": (-93.50, 42.00),
    "nile_delta": (31.00, 30.80), "mumbai_coast": (72.88, 19.05),
    "lake_victoria_shore": (33.00, -0.40), "sahel_savanna": (2.10, 13.50),
}
BANDS = [("blue", 10), ("green", 10), ("red", 10), ("rededge1", 20), ("rededge2", 20),
         ("rededge3", 20), ("nir", 10), ("nir08", 20), ("swir16", 20), ("swir22", 20)]
BAND_NAMES = ["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B11", "B12"]
SNR_IDX = [1, 2, 3, 4, 5, 6, 7, 8, 11, 12]   # positions in S2_SNR_REF (B1..B12 incl. B8A)
CROP, GRID = 128, 2                          # 2 x 2 crops of 128 px at 20 m


# --------------------------------------------------------------------------- fetch
def fetch(out: Path, year: str = "2023"):
    import rasterio
    from rasterio.warp import transform as warp_xy
    from rasterio.windows import from_bounds
    from pystac_client import Client

    cat = Client.open("https://earth-search.aws.element84.com/v1")
    crops, names, meta = [], [], []
    half = CROP * GRID * 20 / 2                       # half window in metres
    for site, (lon, lat) in SITES.items():
        items = list(cat.search(collections=["sentinel-2-l2a"], intersects={"type": "Point", "coordinates": [lon, lat]},
                                datetime=f"{year}-01-01/{year}-12-31", query={"eo:cloud_cover": {"lt": 3}},
                                max_items=40).items())
        items.sort(key=lambda it: it.properties.get("eo:cloud_cover", 100))
        done = False
        for it in items[:6]:
            cube = []
            try:
                for asset, res in BANDS:
                    with rasterio.open(it.assets[asset].href) as ds:
                        xs, ys = warp_xy("EPSG:4326", ds.crs, [lon], [lat])
                        win = from_bounds(xs[0] - half, ys[0] - half, xs[0] + half, ys[0] + half, ds.transform)
                        a = ds.read(1, window=win.round_offsets().round_lengths()).astype(np.float64)
                    n = CROP * GRID
                    if res == 10:
                        a = a[: 2 * n, : 2 * n].reshape(n, 2, n, 2).mean(axis=(1, 3))
                    cube.append(a[:n, :n])
                cube = np.stack(cube, -1)
            except Exception as e:      # network hiccup or tile edge: try the next scene
                print(f"  {site} {it.id}: {e}", flush=True)
                continue
            if cube.shape[:2] != (CROP * GRID, CROP * GRID):
                continue
            kept = 0
            for i in range(GRID):
                for j in range(GRID):
                    c = cube[i * CROP:(i + 1) * CROP, j * CROP:(j + 1) * CROP]
                    if (c == 0).any():
                        continue
                    crops.append(c.astype(np.uint16)); names.append(f"{site}_{i}{j}")
                    meta.append({"name": names[-1], "site": site, "scene": it.id,
                                 "cloud": it.properties.get("eo:cloud_cover"), "date": it.properties.get("datetime")})
                    kept += 1
            print(f"{site}: {it.id} cloud={it.properties.get('eo:cloud_cover'):.2f} kept {kept} crops", flush=True)
            if kept:
                done = True
                break
        if not done:
            print(f"{site}: no usable scene", flush=True)
    np.savez_compressed(out, crops=np.stack(crops), names=np.array(names))
    pd.DataFrame(meta).to_csv(out.with_suffix(".csv"), index=False)
    print(f"wrote {len(crops)} crops -> {out}")


# --------------------------------------------------------------------------- run
def _noise(clean, model, level, key):
    from wptden.noise import S2_SNR_REF, add_noise
    if model == "band":
        inv = 1.0 / S2_SNR_REF[SNR_IDX]
        s = level * inv / inv.mean()
        rng = np.random.default_rng(zlib.crc32(f"{key}|{model}|{level}".encode()))
        return clean + s * rng.standard_normal(clean.shape), s
    noisy, _ = add_noise(clean, "stripe", level, key, 0)
    return noisy, np.full(clean.shape[-1], float(level))


def run_one(job):
    from run_experiments import _metrics, _sigma_hat, ms_methods
    from wptden.data import _stretch
    from wptden.destripe import destripe
    from wptden.wavelets import TreeConfig, denoise_multispectral, pipeline_sure_psnr
    name, raw, model, level, only = job
    clean = _stretch(raw.astype(float))
    noisy, s_true = _noise(clean, model, level, name)
    s_hat = _sigma_hat("ms", noisy)
    base = {"image": name, "site": name.rsplit("_", 1)[0], "noise": model, "level": level,
            "sigma_hat": float(np.mean(s_hat))}
    rows = [{**base, "method": "Noisy", **_metrics("ms", clean, noisy), "time_s": 0.0}]
    for m, fn in ms_methods("main", 4, deep=True).items():
        if m not in only:
            continue
        t0 = time.perf_counter()
        est = fn(noisy, s_hat)[0]
        rows.append({**base, "method": m, **_metrics("ms", clean, est), "time_s": time.perf_counter() - t0})
    # self-assessment of the proposed pipeline with the true noise level
    y = destripe(noisy, s_hat)[0] if model == "stripe" else noisy
    est, risk = denoise_multispectral(y, TreeConfig(basis="sure", rule="bayes", cycle_spins=4), s_true, return_risk=True)
    rows.append({**base, "method": "SURE-known-sigma", **_metrics("ms", clean, est), "time_s": 0.0,
                 "pred_psnr": pipeline_sure_psnr(risk, y.shape)})
    return rows


METHODS = {
    "band": ["Proposed-MS-DS", "Band-OldPaper-WPTfull-Bayes", "PCA-DWT-ChenQian", "Band-BM3D", "BM4D-whitened",
             "FastHyDe", "Band-FFDNet"],
    "stripe": ["Proposed-MS-DS", "Band-OldPaper-WPTfull-Bayes", "PCA-DWT-ChenQian", "Band-BM3D", "BM4D-whitened",
               "FastHyDe", "Band-FFDNet", "BM4D-whitened-DS", "FastHyDe-DS", "Band-FFDNet-DS"],
}


def run(npz: Path, model: str, levels, workers: int, tag: str):
    d = np.load(npz)
    jobs = [(str(n), c, model, float(L), METHODS[model]) for n, c in zip(d["names"], d["crops"]) for L in levels]
    out = ROOT / "results" / f"{tag}_raw.csv"
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, r in enumerate(ex.map(run_one, jobs), 1):
            rows.extend(r)
            print(f"  {i}/{len(jobs)} jobs", flush=True)
            pd.DataFrame(rows).to_csv(out, index=False)
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["fetch", "run"])
    p.add_argument("--npz", type=Path, default=ROOT / "results" / "real_s2_crops.npz")
    p.add_argument("--noise", default="band", choices=["band", "stripe"])
    p.add_argument("--levels", nargs="+", default=["25", "50"])
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--tag", default=None)
    p.add_argument("--max-crops", type=int, default=None, help="for quick tests")
    a = p.parse_args()
    (ROOT / "results").mkdir(exist_ok=True)
    if a.stage == "fetch":
        fetch(a.npz)
    else:
        if a.max_crops:
            d = np.load(a.npz)
            small = a.npz.with_name("real_s2_test.npz")
            np.savez(small, crops=d["crops"][: a.max_crops], names=d["names"][: a.max_crops])
            a.npz = small
        run(a.npz, a.noise, a.levels, a.workers, a.tag or f"real_s2_{a.noise}")
