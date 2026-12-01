"""Summarise results/surevalid_raw.csv: accuracy of the self-assessment and gain of self-tuning.

    python scripts/sure_analysis.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"


def acc_table(d):
    rows = []
    for (nz, lv), g in d.groupby(["noise", "level"]):
        e = g.pred_psnr - g.true_psnr
        rows.append({"noise": nz, "level": lv, "n": len(g), "pred": g.pred_psnr.mean(),
                     "true": g.true_psnr.mean(), "bias_dB": e.mean(), "MAE_dB": e.abs().mean(),
                     "pearson": pearsonr(g.pred_psnr, g.true_psnr)[0],
                     "spearman": spearmanr(g.pred_psnr, g.true_psnr)[0]})
    return pd.DataFrame(rows)


def main():
    df = pd.read_csv(R / "surevalid_raw.csv")
    out = {}
    for var, sel in [("A_known_sureCS", (df.variant == "A_sure_cs_known")),
                     ("F_known_fulltree", (df.variant == "F_full_known")),
                     ("T_blind_lambda1", (df.variant == "T_sure_blind") & (df["lambda"] == 1.0))]:
        t = acc_table(df[sel]); t.insert(0, "variant", var); out[var] = t
        print(f"\n## {var}\n" + t.round(3).to_markdown(index=False))
    pd.concat(out.values()).to_csv(R / "surevalid_accuracy.csv", index=False)

    # pooled across all levels: does the prediction rank images / conditions correctly?
    for var, sel in [("A", df.variant == "A_sure_cs_known"),
                     ("T(blind,l=1)", (df.variant == "T_sure_blind") & (df["lambda"] == 1.0))]:
        g = df[sel]
        print(f"pooled {var}: pearson {pearsonr(g.pred_psnr, g.true_psnr)[0]:.4f}  "
              f"MAE {np.abs(g.pred_psnr - g.true_psnr).mean():.3f} dB")

    # self-tuning: lambda* = argmin predicted risk (= argmax predicted PSNR)
    t = df[df.variant == "T_sure_blind"]
    rows = []
    for (img, nz, lv), g in t.groupby(["image", "noise", "level"]):
        g = g.set_index("lambda")
        lam_star = g.pred_psnr.idxmax()
        rows.append({"noise": nz, "level": lv, "lambda_star": lam_star,
                     "fixed_1": g.loc[1.0, "true_psnr_clip"], "tuned": g.loc[lam_star, "true_psnr_clip"],
                     "oracle": g.true_psnr_clip.max()})
    st = pd.DataFrame(rows)
    s = st.groupby(["noise", "level"]).agg(fixed=("fixed_1", "mean"), tuned=("tuned", "mean"),
                                          oracle=("oracle", "mean"), lam=("lambda_star", "median"))
    s["gain_dB"] = s.tuned - s.fixed
    s["to_oracle_dB"] = s.oracle - s.tuned
    s["frac_improved"] = st.assign(imp=st.tuned >= st.fixed_1 - 1e-9).groupby(["noise", "level"]).imp.mean()
    s.to_csv(R / "surevalid_selftune.csv")
    print("\n## Self-tuning (blind sigma, no CS): PSNR (dB)\n" + s.round(3).to_markdown())


if __name__ == "__main__":
    main()
