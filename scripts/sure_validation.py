"""Validate the whole-pipeline SURE self-assessment and SURE-driven self-tuning.

Per (image, noise, level):
  A  Proposed-MS (SURE tree, cycle spinning), known sigma     -> predicted vs true PSNR
  F  Full-tree WPT, no CS, known sigma (fixed tree reference)  -> predicted vs true PSNR
  T  SURE tree, no CS, BLIND (MAD) sigma, threshold scale
     lambda in LAMBDAS                                         -> predicted vs true PSNR each
     (lambda = 1 is the blind-sigma assessment; argmin predicted = self-tuned choice)
Stripe noise: column offsets are removed first (destripe), then the same procedure;
'known sigma' is the AWGN level (residual stripes are not part of the SURE model).

    python scripts/sure_validation.py --per-class 20 --workers 3 --tag surevalid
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
from wptden.destripe import destripe  # noqa: E402
from wptden.metrics import psnr  # noqa: E402
from wptden.noise import add_noise  # noqa: E402
from wptden.wavelets import (TreeConfig, denoise_multispectral, mad_sigma,  # noqa: E402
                             pipeline_sure_psnr)

LAMBDAS = [0.5, 0.7, 0.85, 1.0, 1.2, 1.5]
CONDS = [("awgn", L) for L in (10.0, 25.0, 50.0, 75.0)] + \
        [("band", L) for L in (10.0, 25.0, 50.0, 75.0)] + \
        [("stripe", L) for L in (25.0, 50.0, 75.0)]


def job(args):
    s, nz, lv = args
    x = s.image
    y, info = add_noise(x, nz, lv, s.name, 0)
    known = np.asarray(info.get("sigmas", np.full(x.shape[-1], lv)), float)
    blind = np.array([mad_sigma(y[..., k]) for k in range(x.shape[-1])])
    if nz == "stripe":
        y = destripe(y, blind)[0]
    rows = []

    def rec(variant, lam, sig, cfg):
        est, risk = denoise_multispectral(y, cfg, sig, return_risk=True)
        rows.append({"image": s.name, "label": s.label, "noise": nz, "level": lv, "variant": variant,
                     "lambda": lam, "pred_psnr": pipeline_sure_psnr(risk, y.shape),
                     "true_psnr": psnr(x, est), "true_psnr_clip": psnr(x, np.clip(est, 0, 255))})

    rec("A_sure_cs_known", 1.0, known, TreeConfig(basis="sure", cycle_spins=4))
    rec("F_full_known", 1.0, known, TreeConfig(basis="full"))
    for lam in LAMBDAS:
        rec("T_sure_blind", lam, blind, TreeConfig(basis="sure", t_scale=lam))
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=ROOT / "data/EuroSAT_MS_10c/test")
    p.add_argument("--per-class", type=int, default=20)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--tag", default="surevalid")
    a = p.parse_args()
    S = load_eurosat(a.data, None, a.per_class, kind="ms")
    jobs = [(s, nz, lv) for s in S for nz, lv in CONDS]
    out = ROOT / "results" / f"{a.tag}_raw.csv"
    print(f"{len(S)} images, {len(jobs)} jobs", flush=True)
    rows = []
    with ProcessPoolExecutor(a.workers, mp_context=mp.get_context("spawn")) as ex:
        for i, r in enumerate(ex.map(job, jobs, chunksize=2), 1):
            rows.extend(r)
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)}", flush=True)
                pd.DataFrame(rows).to_csv(out, index=False)
    pd.DataFrame(rows).to_csv(out, index=False)
    print("wrote", out)


if __name__ == "__main__":
    main()
