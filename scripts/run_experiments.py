"""Denoising benchmark: one CSV row per (image, noise level, seed, method).

Suites
------
main         proposed method vs. all baselines
ablation     tree shape {dwt, full, entropy, sure} x rule {universal, sure, bayes}
sensitivity  wavelet {db4, db8, sym8, coif3} x level {2, 3, 4} (proposed, no CS)

Noise models (--noise): awgn | band (ms only) | pg | stripe.  Levels (--levels):
sigma values, or "alpha:sigma_r" pairs for pg (e.g. 1:5 4:10 10:20).
Poisson-Gaussian data are denoised in the generalised-Anscombe domain by
EVERY method (same pipeline for all), then inverted.

All methods receive the same blind MAD noise estimate.

Examples
--------
python scripts/run_experiments.py --synthetic --suite all --tag smoke
python scripts/run_experiments.py --data data/EuroSAT_MS_10c/test --kind gray --suite all --deep --tag eurosat_gray_awgn
python scripts/run_experiments.py --data data/EuroSAT_MS_10c/test --kind ms --noise band --suite main --deep --tag eurosat_ms_band
python scripts/run_experiments.py --data data/EuroSAT_MS_10c/test --kind ms --noise pg --levels 1:5 4:10 10:20 --tag eurosat_ms_pg
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wptden.baselines import BASELINES  # noqa: E402
from wptden.data import load_eurosat, synthetic_samples  # noqa: E402
from wptden.destripe import destripe  # noqa: E402
from wptden.metrics import PEAK, all_metrics, psnr, sam_deg, ssim  # noqa: E402
from wptden.noise import add_noise, gat, inverse_gat  # noqa: E402
from wptden.wavelets import (TreeConfig, denoise_multispectral, denoise_tree,  # noqa: E402
                             mad_sigma)


# --------------------------------------------------------------------------
# Method registries: name -> fn(noisy, sigma_hat) -> (estimate, extra dict)
# --------------------------------------------------------------------------
def _tree(cfg):
    def run(y, s):
        out, info = denoise_tree(y, s, cfg)
        return out, {"n_leaves": info.n_leaves, "mean_depth": info.mean_depth}
    return run


def _plain(fn):
    return lambda y, s: (fn(y, s), {})


def gray_methods(suite: str, cs: int, deep: bool) -> dict:
    m = {}
    if suite in ("main", "all"):
        m["Proposed"] = _tree(TreeConfig(basis="sure", rule="bayes", cycle_spins=cs))
        m["Proposed-noCS"] = _tree(TreeConfig(basis="sure", rule="bayes"))
        m["OldPaper-WPTfull-Bayes"] = _tree(TreeConfig(basis="full", rule="bayes"))
        for name, fn in BASELINES.items():
            m[name] = _plain(fn)
        if deep:
            from wptden.deep import DEEP
            for name, fn in DEEP.items():
                m[name] = _plain(fn)
    if suite in ("ablation", "all"):
        for basis in ["dwt", "full", "entropy", "sure"]:
            for rule in ["universal", "sure", "bayes"]:
                m[f"T-{basis}-{rule}"] = _tree(TreeConfig(basis=basis, rule=rule))
    if suite in ("sensitivity", "all"):
        for wv in ["db4", "db8", "sym8", "coif3"]:
            for lvl in [2, 3, 4]:
                m[f"S-{wv}-L{lvl}"] = _tree(TreeConfig(wavelet=wv, level=lvl, basis="sure", rule="bayes"))
    return m


def _per_band(fn):
    return lambda y, s: (np.stack([fn(y[..., k], s[k]) for k in range(y.shape[-1])], -1), {})


def _bm4d_whitened(y, s):
    import bm4d
    z = y / s
    return np.asarray(bm4d.bm4d(z, sigma_psd=1.0)) * s


def ms_methods(suite: str, cs: int, deep: bool) -> dict:
    sb = TreeConfig(basis="sure", rule="bayes")
    sb_cs = TreeConfig(basis="sure", rule="bayes", cycle_spins=cs)
    m = {}
    if suite in ("main", "all"):
        m["Proposed-MS"] = lambda y, s: (denoise_multispectral(y, sb_cs, s), {})
        m["Proposed-MS-noCS"] = lambda y, s: (denoise_multispectral(y, sb, s), {})
        m["Proposed-MS-DS"] = lambda y, s: (denoise_multispectral(destripe(y, s)[0], sb_cs, s), {})
        m["PCA-noWhiten-Tree"] = lambda y, s: (denoise_multispectral(y, sb, s, whiten=False), {})
        m["PCA-DWT-ChenQian"] = lambda y, s: (denoise_multispectral(
            y, TreeConfig(basis="dwt", rule="bayes"), s, whiten=False), {})
        m["Band-Tree-sure-bayes"] = lambda y, s: (denoise_multispectral(y, sb, s, use_pca=False), {})
        m["Band-OldPaper-WPTfull-Bayes"] = lambda y, s: (denoise_multispectral(
            y, TreeConfig(basis="full", rule="bayes"), s, use_pca=False), {})
        m["Band-BM3D"] = _per_band(BASELINES["BM3D"])
        m["Band-NLM"] = _per_band(BASELINES["NLM"])
        m["BM4D-whitened"] = lambda y, s: (_bm4d_whitened(y, s), {})
        m["BM4D-whitened-DS"] = lambda y, s: (_bm4d_whitened(destripe(y, s)[0], s), {})
        from wptden.fasthyde import fasthyde
        m["FastHyDe"] = lambda y, s: (fasthyde(y, s), {})
        m["FastHyDe-DS"] = lambda y, s: (fasthyde(destripe(y, s)[0], s), {})
        if deep:
            from wptden.deep import DEEP
            m["Band-FFDNet"] = _per_band(DEEP["FFDNet"])
            m["Band-FFDNet-DS"] = lambda y, s: (_per_band(DEEP["FFDNet"])(destripe(y, s)[0], s)[0], {})
            m["Band-DnCNN-blind"] = _per_band(DEEP["DnCNN-blind"])
    return m


# --------------------------------------------------------------------------
def _metrics(kind, ref, est):
    if kind == "gray":
        return all_metrics(ref, est)
    est = np.clip(est, 0, PEAK)
    return {"psnr": psnr(ref, est),
            "ssim": float(np.mean([ssim(ref[..., k], est[..., k]) for k in range(ref.shape[-1])])),
            "sam": sam_deg(ref, est)}


def _sigma_hat(kind, y):
    if kind == "gray":
        return mad_sigma(y)
    return np.array([mad_sigma(y[..., k]) for k in range(y.shape[-1])])


def run_one(job):
    sample, noise, level, seed, kind, suite, cs, deep, only = job[:9]
    drop = job[9] if len(job) > 9 else None
    clean = sample.image
    noisy, info = add_noise(clean, noise, level, sample.name, seed)
    if drop:   # remove bands AFTER noise generation (noise stays per original band)
        clean = np.delete(clean, drop, axis=-1)
        noisy = np.delete(noisy, drop, axis=-1)
    methods = gray_methods(suite, cs, deep) if kind == "gray" else ms_methods(suite, cs, deep)
    if only:
        methods = {k: v for k, v in methods.items() if k in only}

    # Poisson-Gaussian: every method works in the (rescaled) GAT domain
    if noise == "pg":
        alpha, sr = level
        k = PEAK / gat(np.array(PEAK), alpha, sr)
        fwd = lambda z: gat(z, alpha, sr) * k            # noqa: E731
        inv = lambda d: inverse_gat(d / k, alpha, sr)    # noqa: E731
    else:
        fwd = inv = (lambda z: z)

    y = fwd(noisy)
    s_hat = _sigma_hat(kind, y)
    lvl = f"{level[0]}:{level[1]}" if noise == "pg" else level
    base = {"image": sample.name, "label": sample.label, "noise": noise, "level": lvl,
            "seed": seed, "sigma_hat": float(np.mean(s_hat))}
    rows = [{**base, "method": "Noisy", **_metrics(kind, clean, noisy), "time_s": 0.0}]
    for name, fn in methods.items():
        t0 = time.perf_counter()
        est, extra = fn(y, s_hat)
        est = inv(est)
        dt = time.perf_counter() - t0
        rows.append({**base, "method": name, **_metrics(kind, clean, est), "time_s": dt, **extra})
    return rows


def _parse_levels(noise, levels):
    if noise == "pg":
        return [tuple(float(v) for v in L.split(":")) for L in levels]
    return [float(L) for L in levels]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", type=Path)
    p.add_argument("--synthetic", action="store_true")
    p.add_argument("--kind", default="gray", choices=["gray", "ms"])
    p.add_argument("--classes", nargs="*", default=None, help="default: all class folders")
    p.add_argument("--per-class", type=int, default=1000)
    p.add_argument("--noise", default="awgn", choices=["awgn", "band", "pg", "stripe"])
    p.add_argument("--levels", nargs="+", default=None)
    p.add_argument("--seeds", type=int, default=3)
    p.add_argument("--suite", default="main", choices=["main", "ablation", "sensitivity", "all"])
    p.add_argument("--cycle-spins", type=int, default=4)
    p.add_argument("--deep", action="store_true", help="include DnCNN / FFDNet (needs torch + weights)")
    p.add_argument("--methods", nargs="*", default=None)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--tag", default="run")
    p.add_argument("--resume", action="store_true", help="continue from an existing checkpoint CSV")
    p.add_argument("--drop-bands", type=int, nargs="*", default=None,
                   help="band indices removed after noise generation (e.g. 0 9 10 = B1, B9, B10)")
    a = p.parse_args()

    if a.noise == "band" and a.kind != "ms":
        sys.exit("--noise band needs --kind ms")
    levels = a.levels or (["1:5", "4:10", "10:20"] if a.noise == "pg" else ["10", "25", "50", "75"])
    levels = _parse_levels(a.noise, levels)

    if a.synthetic:
        samples = synthetic_samples(6, bands=13 if a.kind == "ms" else 0)
    elif a.data:
        samples = load_eurosat(a.data, a.classes, a.per_class, kind=a.kind)
    else:
        sys.exit("give --data or --synthetic")
    print(f"{len(samples)} images | kind={a.kind} noise={a.noise} levels={levels} "
          f"seeds={a.seeds} suite={a.suite} deep={a.deep}", flush=True)

    jobs = [(s, a.noise, L, sd, a.kind, a.suite, a.cycle_spins, a.deep, a.methods, a.drop_bands)
            for s in samples for L in levels for sd in range(a.seeds)]
    rows = []
    out = ROOT / "results" / f"{a.tag}_raw.csv"
    out.parent.mkdir(exist_ok=True)
    if a.resume and out.exists():   # skip (image, level, seed) already in the checkpoint
        old = pd.read_csv(out)
        rows = old.to_dict("records")
        lv = lambda L: f"{L[0]}:{L[1]}" if isinstance(L, tuple) else str(float(L))  # noqa: E731
        done = set(zip(old.image, old.level.astype(str), old.seed))
        jobs = [j for j in jobs if (j[0].name, lv(j[2]), j[3]) not in done]
        print(f"resume: {len(old)} rows kept, {len(jobs)} jobs left", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for i, r in enumerate(ex.map(run_one, jobs, chunksize=2), 1):
            rows.extend(r)
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} jobs", flush=True)
                pd.DataFrame(rows).to_csv(out, index=False)   # checkpoint
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
