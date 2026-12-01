"""How accurate must the noise level be for the whole-pipeline SURE self-assessment?

The true per-band sigma is multiplied by (1 + e) for e in ERRORS before denoising
and risk estimation; predicted and true PSNR are recorded. SURE tree, no cycle
spinning (the divergence formula is the same; cycle spinning only averages it).

    python scripts/sure_sigma_sensitivity.py --per-class 20 --workers 3
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wptden.data import load_eurosat  # noqa: E402
from wptden.metrics import psnr  # noqa: E402
from wptden.noise import add_noise  # noqa: E402
from wptden.wavelets import TreeConfig, denoise_multispectral, pipeline_sure_psnr  # noqa: E402

ERRORS = [-0.05, -0.02, -0.01, 0.0, 0.01, 0.02, 0.05]
CONDS = [("awgn", 25.0), ("awgn", 50.0), ("band", 25.0), ("band", 50.0)]


def job(args):
    s, nz, lv = args
    y, info = add_noise(s.image, nz, lv, s.name, 0)
    true_sig = np.asarray(info.get("sigmas", np.full(s.image.shape[-1], lv)), float)
    rows = []
    for e in ERRORS:
        est, risk = denoise_multispectral(y, TreeConfig(basis="sure"), true_sig * (1 + e), return_risk=True)
        rows.append({"image": s.name, "noise": nz, "level": lv, "sigma_error": e,
                     "pred_psnr": pipeline_sure_psnr(risk, y.shape), "true_psnr": psnr(s.image, est)})
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--per-class", type=int, default=20)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--tag", default="suresig")
    a = p.parse_args()
    S = load_eurosat(ROOT / "data/EuroSAT_MS_10c/test", None, a.per_class, kind="ms")
    jobs = [(s, nz, lv) for s in S for nz, lv in CONDS]
    rows = []
    with ProcessPoolExecutor(a.workers, mp_context=mp.get_context("spawn")) as ex:
        for i, r in enumerate(ex.map(job, jobs, chunksize=4), 1):
            rows.extend(r)
            if i % max(1, len(jobs) // 10) == 0:
                print(f"  {i}/{len(jobs)}", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(ROOT / "results" / f"{a.tag}_raw.csv", index=False)
    d["err"] = d.pred_psnr - d.true_psnr
    print(d.pivot_table(index=["noise", "level"], columns="sigma_error", values="err").round(2).to_markdown())


if __name__ == "__main__":
    main()
