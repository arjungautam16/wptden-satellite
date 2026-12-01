"""Summarise a raw results CSV into paper tables.

    python scripts/analyze.py results/eurosat_gray_awgn_raw.csv --ref Proposed

Writes <stem>_summary.csv, <stem>_ablation.csv, <stem>_sensitivity.csv,
<stem>_stats.csv and prints Markdown tables. Noise seeds are averaged per
image BEFORE any statistics, so n = number of source images in every test.
Accepts both the new ('level') and the pilot ('sigma') CSV layout.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wptden.metrics import holm, paired_test  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", type=Path)
    p.add_argument("--ref", default="Proposed")
    p.add_argument("--metric", default="psnr")
    a = p.parse_args()

    df = pd.read_csv(a.csv)
    L = "level" if "level" in df else "sigma"
    df[L] = df[L].astype(str)
    metrics = [m for m in ["psnr", "ssim", "epi", "sam"] if m in df]
    per_img = df.groupby(["method", L, "image", "label"], as_index=False)[metrics + ["time_s"]].mean()
    stem = a.csv.with_suffix("").as_posix().removesuffix("_raw")
    if "noise" in df:
        print(f"# {a.csv.name}  (noise: {', '.join(df.noise.unique())}, "
              f"{per_img.image.nunique()} images, {df.seed.nunique()} seeds)")

    summ = per_img.groupby(["method", L])[metrics + ["time_s"]].agg(["mean", "std"])
    summ.to_csv(f"{stem}_summary.csv")

    main_methods = per_img[~per_img.method.str.match(r"^[TS]-")]
    for met in metrics:
        piv = main_methods.pivot_table(index="method", columns=L, values=met, aggfunc="mean")
        piv["avg"] = piv.mean(axis=1)
        asc = met == "sam"
        print(f"\n## Mean {met.upper()} by noise level\n")
        print(piv.sort_values("avg", ascending=asc).round(3 if met != "psnr" else 2).to_markdown())

    abl = per_img[per_img.method.str.startswith("T-")].copy()
    if len(abl):
        abl[["_", "basis", "rule"]] = abl.method.str.split("-", n=2, expand=True)
        grid = abl.pivot_table(index=[L, "basis"], columns="rule", values=a.metric, aggfunc="mean")
        grid.to_csv(f"{stem}_ablation.csv")
        print(f"\n## Ablation ({a.metric.upper()}): tree shape x threshold rule\n")
        print(grid.round(2).to_markdown())

    sen = per_img[per_img.method.str.startswith("S-")].copy()
    if len(sen):
        sen[["_", "wavelet", "lv"]] = sen.method.str.split("-", n=2, expand=True)
        grid = sen.pivot_table(index=[L, "wavelet"], columns="lv", values=a.metric, aggfunc="mean")
        grid.to_csv(f"{stem}_sensitivity.csv")
        print(f"\n## Sensitivity ({a.metric.upper()}): wavelet x decomposition level\n")
        print(grid.round(2).to_markdown())

    rows = []
    for lv, g in per_img.groupby(L):
        w = g.pivot_table(index="image", columns="method", values=a.metric)
        if a.ref not in w:
            continue
        others = [m for m in w.columns if m not in (a.ref, "Noisy") and not m[:2] in ("T-", "S-")]
        res = []
        for m in others:
            pair = w[[a.ref, m]].dropna()   # methods may run on image subsets
            if len(pair) >= 5:
                res.append({L: lv, "vs": m, **paired_test(pair[a.ref], pair[m])})
        if not res:
            continue
        adj = holm([r["p_t"] for r in res])
        for r, pa in zip(res, adj):
            r["p_holm"] = pa
        rows.extend(res)
    if rows:
        st = pd.DataFrame(rows)
        st.to_csv(f"{stem}_stats.csv", index=False)
        print(f"\n## {a.ref} vs others ({a.metric.upper()} difference, 95% bootstrap CI, d_z, Holm p)\n")
        print(st[[L, "vs", "mean_diff", "ci_lo", "ci_hi", "d_z", "p_holm"]]
              .round(4).to_markdown(index=False))

    rt = per_img.groupby("method").time_s.mean().sort_values() * 1000
    print("\n## Mean runtime (ms / image; contended if run in parallel)\n")
    print(rt.round(2).to_markdown())

    if "sigma_hat" in df:
        print("\n## Noise-estimate check (level vs mean MAD estimate)\n")
        print(df.groupby(L).sigma_hat.mean().round(2).to_markdown())


if __name__ == "__main__":
    main()
