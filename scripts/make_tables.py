"""Build paper/results_tables.tex from the raw result CSVs (no hand-copied numbers).

    python scripts/make_tables.py
"""
from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
R = ROOT / "results"
OUT = ROOT / "paper" / "results_tables.tex"

NAMES = {
    "Proposed": "Proposed (grey)", "Proposed-MS-DS": "Proposed-MS-DS", "Proposed-MS": "Proposed-MS",
    "Proposed-MS-noCS": "\\quad w/o cycle spinning", "PCA-noWhiten-Tree": "\\quad w/o CS, w/o whitening",
    "Band-Tree-sure-bayes": "\\quad w/o CS, w/o PCA (band-wise)", "FastHyDe": "FastHyDe",
    "OldPaper-WPTfull-Bayes": "Full-WPT (BayesShrink)", "Band-OldPaper-WPTfull-Bayes": "Full-WPT (BayesShrink)",
    "PCA-DWT-ChenQian": "PCA+DWT (Chen--Qian)", "Band-NLM": "NLM", "NLM": "NLM",
    "Band-BM3D": "BM3D", "BM3D": "BM3D", "BM4D-whitened": "BM4D",
    "Band-DnCNN-blind": "DnCNN-blind$^\\dagger$", "DnCNN-blind": "DnCNN-blind$^\\dagger$",
    "Band-FFDNet": "FFDNet$^\\dagger$", "FFDNet": "FFDNet$^\\dagger$",
    "Median5x5": "Median $5\\times5$", "Wiener5x5": "Wiener $5\\times5$",
    "skimage-BayesShrink": "DWT BayesShrink", "Noisy": "Noisy", "Clean": "Clean (reference)",
}


def lvl_label(v):
    s = str(v)
    return s[:-2] if s.endswith(".0") else s.replace(".0", "")


def fmt_table(piv, caption, label, higher_better=None, digits=2, note="", bold=True):
    """piv: index=method, columns=column labels. higher_better: dict col -> bool."""
    higher_better = higher_better or {c: True for c in piv.columns}
    best = {c: (piv[c].max() if higher_better.get(c, True) else piv[c].min()) for c in piv.columns}
    cols = list(piv.columns)
    cap = caption + (" Best values in bold." if bold else "")
    lines = ["\\begin{table}[t]\\centering\\small", f"\\caption{{{cap}}}\\label{{{label}}}",
             "\\begin{tabular}{l" + "r" * len(cols) + "}", "\\toprule",
             "Method & " + " & ".join(str(c) for c in cols) + " \\\\", "\\midrule"]
    for m, row in piv.iterrows():
        cells = []
        for c in cols:
            v = row[c]
            if pd.isna(v):
                cells.append("--")
                continue
            s = f"{v:.{digits}f}"
            cells.append(f"\\best{{{s}}}" if bold and m != "Noisy" and f"{v:.{digits}f}" == f"{best[c]:.{digits}f}" else s)
        lines.append(NAMES.get(m, m) + " & " + " & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    if len(cols) >= 6:   # wide table: smaller font, tighter columns (sn-jnl safe)
        lines[0] = "\\begin{table}[t]\\centering\\footnotesize\\setlength{\\tabcolsep}{3pt}"
    if note:
        lines.append(f"\\par\\smallskip\\footnotesize {note}")
    lines.append("\\end{table}\n")
    return "\n".join(lines)


def per_image(df, L="level"):
    return df.groupby(["method", L, "image"], as_index=False)[["psnr", "ssim"] + (["sam"] if "sam" in df else [])].mean()


def psnr_by_level(csv, methods, extra_avg=True):
    df = pd.read_csv(csv)
    df["level"] = df["level"].astype(str)
    pi = per_image(df)
    piv = pi[pi.method.isin(methods)].pivot_table(index="method", columns="level", values="psnr")
    piv.columns = [f"$\\sigma$={lvl_label(c)}" if ":" not in c else lvl_label(c) for c in piv.columns]
    if extra_avg:
        piv["Avg"] = piv.mean(axis=1)
    return piv.reindex([m for m in methods if m in piv.index]), pi


DAG = "$^\\dagger$ trained CNN, public grey-level weights applied band by band."


def main():
    parts = []

    # ---- 1. grey-level ----------------------------------------------------
    gm = ["Proposed", "OldPaper-WPTfull-Bayes", "skimage-BayesShrink", "NLM", "BM3D",
          "DnCNN-blind", "FFDNet", "Median5x5", "Wiener5x5", "Noisy"]
    for csv, name, n in [(R / "eurosat_gray_awgn_raw.csv", "EuroSAT (luminance, $64\\times64$, 400 images)", "eurosat"),
                         (R / "nwpu_gray_awgn_raw.csv", "NWPU-RESISC45 ($256\\times256$, 45 images)", "nwpu")]:
        if csv.exists():
            piv, _ = psnr_by_level(csv, gm)
            parts.append(fmt_table(piv, f"Grey-level AWGN, PSNR (dB): {name}.", f"tab:grey-{n}", note=DAG))

    # ---- 2. multispectral light tier: role of whitening --------------------
    lm = ["Proposed-MS", "Proposed-MS-noCS", "PCA-noWhiten-Tree", "Band-Tree-sure-bayes",
          "PCA-DWT-ChenQian", "Band-OldPaper-WPTfull-Bayes", "Band-NLM", "Noisy"]
    cols = {}
    for nz in ["awgn", "band", "pg", "stripe"]:
        csv = R / f"eurosat_ms_{nz}_light_raw.csv"
        if csv.exists():
            piv, pi = psnr_by_level(csv, lm)
            cols[nz] = piv["Avg"]
            if nz == "band":
                sam = pi[pi.method.isin(lm)].groupby("method").sam.mean()
                piv["SAM"] = sam
                parts.append(fmt_table(piv, "13-band EuroSAT-MS, band-dependent noise (light tier: 400 images, "
                                       "2 seeds). PSNR (dB) per mean noise level and mean SAM (degrees).",
                                       "tab:ms-band", higher_better={**{c: True for c in piv.columns}, "SAM": False}))
    if cols:
        t = pd.DataFrame(cols).reindex(lm)
        t.columns = ["AWGN", "Band", "Poisson--Gauss.", "Stripe"][:len(t.columns)]
        parts.append(fmt_table(t, "Light tier: mean PSNR (dB) over noise levels for each noise model. "
                               "Ablation rows are nested: w/o CS removes cycle spinning, and the two rows below it additionally remove "
                               "whitening or PCA. Whitening is neutral under AWGN/GAT and essential under band-dependent noise.",
                               "tab:ms-light"))

    # ---- 3. heavy tier ------------------------------------------------------
    hm = ["Proposed-MS-DS", "Band-OldPaper-WPTfull-Bayes", "PCA-DWT-ChenQian", "Band-NLM",
          "Band-BM3D", "BM4D-whitened", "FastHyDe", "Band-DnCNN-blind", "Band-FFDNet", "Noisy"]
    src = {"awgn": "kaggle_pg_awgn", "band": "kaggle_band_stripe", "pg": "kaggle_pg_awgn", "stripe": "kaggle_band_stripe"}
    ps, sa, rt, ss, sig = {}, {}, [], {}, {}
    for nz, d in src.items():
        csv = R / d / f"eurosat_ms_{nz}_heavy_raw.csv"
        if not csv.exists():
            continue
        df = pd.read_csv(csv)
        fh = R / f"eurosat_ms_{nz}_fh_raw.csv"
        if fh.exists():
            f = pd.read_csv(fh)
            df = pd.concat([df, f[f.method == "FastHyDe"]])
        df = df[df.method.isin(hm)]
        ps[nz] = df.groupby("method").psnr.mean()
        sa[nz] = df.groupby("method").sam.mean()
        ss[nz] = df.groupby("method").ssim.mean()
        pim = df.groupby(["method", "image"]).psnr.mean().unstack(0)   # per image, mean over levels
        sig[nz] = pim
        rt.append(df.groupby("method").time_s.mean())
    if ps:
        lab = {"awgn": "AWGN", "band": "Band", "pg": "P--G", "stripe": "Stripe"}
        order = [m for m in hm if m in ps[next(iter(ps))].index]
        t = pd.concat({lab[k]: v for k, v in ps.items()}, axis=1)
        parts.append(fmt_table(t.reindex(order),
                               "Heavy tier (100 images, 1 seed): mean PSNR (dB) over three noise levels per "
                               "model ($\\sigma\\in\\{25,50,75\\}$ for AWGN, band and stripe noise; "
                               "$(\\alpha,\\sigma_r)\\in\\{(1,5),(4,10),(10,20)\\}$ for P--G).", "tab:heavy",
                               note=DAG + " P--G: Poisson--Gaussian, processed in the GAT domain by every method."))
        t3 = pd.concat({lab[k]: v for k, v in ss.items()}, axis=1)
        parts.append(fmt_table(t3.reindex(order), "Heavy tier: mean SSIM (averaged over bands).",
                               "tab:heavy-ssim", digits=3))
        from wptden.metrics import holm, paired_test
        rows = {}
        for nz, w in sig.items():
            ref = "Proposed-MS-DS"
            others = [m for m in order if m not in (ref, "Noisy") and m in w]
            res = [paired_test(w[ref], w[m]) for m in others]
            padj = holm([r["p_t"] for r in res])
            for m, r, pa in zip(others, res, padj):
                star = "" if pa >= 0.05 else ("$^{*}$" if pa >= 0.001 else "$^{**}$")
                rows.setdefault(NAMES.get(m, m), {})[lab[nz]] = \
                    (f"{r['mean_diff']:+.2f}{star}", f"[{r['ci_lo']:+.2f}, {r['ci_hi']:+.2f}]")
        st = pd.DataFrame(rows).T[[lab[k] for k in lab if lab[k] in pd.DataFrame(rows).T.columns]]
        L = ["\\begin{table}[t]\\centering\\footnotesize\\setlength{\\tabcolsep}{4pt}",
             "\\caption{Heavy tier: paired PSNR difference (dB) of Proposed-MS-DS minus each baseline, "
             "per image averaged over the three noise levels ($n=100$), with 95\\% bootstrap confidence "
             "intervals. Positive values favour the proposed method. Holm-corrected paired $t$-tests within "
             "each noise model: $^{*}p<0.05$, $^{**}p<0.001$; no mark: not significant.}\\label{tab:heavy-stats}",
             "\\begin{tabular}{l" + "c" * len(st.columns) + "}", "\\toprule",
             "Baseline & " + " & ".join(st.columns) + " \\\\", "\\midrule"]
        for i in st.index:
            L.append(f"{i} & " + " & ".join(c[0] for c in st.loc[i]) + " \\\\")
            L.append(" & " + " & ".join(f"{c[1]}" for c in st.loc[i]) + " \\\\[2pt]")
        L += ["\\bottomrule", "\\end{tabular}", "\\end{table}\n"]
        parts.append("\n".join(L))
        t2 = pd.concat({lab[k]: v for k, v in sa.items()}, axis=1)
        parts.append(fmt_table(t2.reindex(order), "Heavy tier: mean spectral angle (SAM, degrees; lower is "
                               "better).", "tab:heavy-sam", higher_better={c: False for c in t2.columns}))

    # ---- 3b. real Sentinel-2 crops (native 20 m) -------------------------------
    rb, rs = R / "kaggle_real_band" / "real_s2_band_raw.csv", R / "kaggle_real_stripe" / "real_s2_stripe_raw.csv"
    if rb.exists() and rs.exists():
        d = pd.concat([pd.read_csv(rb), pd.read_csv(rs)])
        d = d[d.method != "SURE-known-sigma"]
        d["col"] = d.noise.map({"band": "Band", "stripe": "Stripe"}) + " " + d.level.map(lambda v: f"{v:g}")
        t = d.pivot_table(index="method", columns="col", values="psnr")
        rm = ["Proposed-MS-DS", "Band-OldPaper-WPTfull-Bayes", "PCA-DWT-ChenQian", "Band-BM3D", "BM4D-whitened",
              "FastHyDe", "Band-FFDNet", "BM4D-whitened-DS", "FastHyDe-DS", "Band-FFDNet-DS", "Noisy"]
        names = {"BM4D-whitened-DS": "BM4D + destriping", "FastHyDe-DS": "FastHyDe + destriping",
                 "Band-FFDNet-DS": "FFDNet$^\\dagger$ + destriping"}
        t = t.reindex([m for m in rm if m in t.index])
        tab = fmt_table(t, "Real Sentinel-2 L2A crops (32 crops of $128\\times128$ pixels from 8 sites, ten bands "
                        "at their native 10/20\\,m resolution on a 20\\,m grid): mean PSNR (dB) with synthetic noise.",
                        "tab:real", note=DAG + " Destriped variants are evaluated only under stripe noise.")
        for k, v in names.items():
            tab = tab.replace("\n" + k + " &", "\n" + v + " &")
        parts.append(tab)

    # ---- 4. ablation & sensitivity (grey) ------------------------------------
    ab = R / "eurosat_gray_awgn_ablation.csv"
    if ab.exists():
        a = pd.read_csv(ab)
        a = a[a.level.isin([25.0, 50.0])]
        t = a.pivot_table(index="basis", columns="level", values=["universal", "sure", "bayes"])
        short = {"universal": "Univ.", "sure": "SURE", "bayes": "Bayes"}
        t.columns = [f"{short[r]} {lvl_label(l)}" for r, l in t.columns]
        t = t.reindex(["dwt", "full", "entropy", "sure"])
        t.index = ["DWT tree", "Full WPT", "Entropy best basis", "SURE best basis (ours)"]
        parts.append(fmt_table(t, "Ablation (grey EuroSAT, no cycle spinning): tree shape $\\times$ threshold "
                               "rule (Univ.: VisuShrink, SURE: SureShrink, Bayes: BayesShrink) at $\\sigma=25$ and 50, PSNR (dB).", "tab:ablation"))
    se = R / "eurosat_gray_awgn_sensitivity.csv"
    if se.exists():
        s = pd.read_csv(se)
        t = s.pivot_table(index="wavelet", columns="level", values="L3")
        t.columns = [f"$\\sigma$={lvl_label(c)}" for c in t.columns]
        parts.append(fmt_table(t, "Sensitivity to the wavelet (grey EuroSAT, depth 3, PSNR dB). On $64\\times64$ "
                               "tiles long filters cannot reach the requested depth.", "tab:sensitivity"))

    # ---- 4b. single-worker runtime -------------------------------------------
    rcsv = R / "runtime_ms_band_raw.csv"
    if rcsv.exists():
        d = pd.read_csv(rcsv)
        d = d[d.method != "Noisy"]
        t = d.groupby("method").agg(**{"Time (s)": ("time_s", "mean"), "PSNR (dB)": ("psnr", "mean")})
        bm4d = t.loc["BM4D-whitened", "Time (s)"] if "BM4D-whitened" in t.index else None
        if bm4d:
            t["Time / BM4D"] = t["Time (s)"] / bm4d
        t = t.sort_values("Time (s)")
        t.index = [{"Proposed-MS-noCS": "Proposed-MS w/o CS", "PCA-noWhiten-Tree": "Proposed-MS w/o CS, w/o whitening",
                    "Band-Tree-sure-bayes": "Proposed-MS w/o CS, w/o PCA"}.get(m, NAMES.get(m, m)) for m in t.index]
        parts.append(fmt_table(t, "Run time per $64\\times64\\times13$ image, one worker process "
                               "(Intel i7-8650U, 4 cores, no other job running), band-dependent "
                               "noise $\\bar\\sigma=50$, 20 images.", "tab:runtime",
                               bold=False,
                               note="$^\\dagger$ trained CNN, public grey-level weights applied band by band."))

    # ---- 4c. self-assessment & self-tuning -------------------------------------
    sa = R / "surevalid_accuracy.csv"
    if sa.exists():
        d = pd.read_csv(sa)
        d["cond"] = d.noise.str.replace("awgn", "AWGN").str.replace("band", "Band").str.replace("stripe", "Stripe") \
            + " " + d.level.map(lambda v: f"{v:g}")
        piv = d.pivot_table(index="cond", columns="variant", values=["bias_dB", "MAE_dB", "pearson"], sort=False)
        t = pd.DataFrame({
            "Prop. bias": piv[("bias_dB", "A_known_sureCS")], "Prop. MAE": piv[("MAE_dB", "A_known_sureCS")],
            "Prop. $r$": piv[("pearson", "A_known_sureCS")],
            "Full bias": piv[("bias_dB", "F_known_fulltree")], "Full MAE": piv[("MAE_dB", "F_known_fulltree")],
            "Blind bias": piv[("bias_dB", "T_blind_lambda1")]})
        lines = fmt_table(t, "Self-assessment: predicted minus true PSNR (dB) over 200 images per condition. "
                          "Prop.: proposed method with the calibrated noise level; Full: fixed full tree, no "
                          "cycle spinning; Blind: noise level estimated by MAD, SURE tree without cycle spinning, $\\lambda=1$. Stripe: SURE "
                          "computed after destriping, which is treated as fixed pre-processing. $r$: Pearson correlation of "
                          "predicted and true PSNR across images.", "tab:selfassess",
                          higher_better={c: False for c in t.columns} | {"Prop. $r$": True}, bold=False)
        parts.append(lines.replace("Method &", "Condition &"))
    stt = R / "surevalid_selftune.csv"
    if stt.exists():
        d = pd.read_csv(stt)
        d["cond"] = d.noise.str.replace("awgn", "AWGN").str.replace("band", "Band").str.replace("stripe", "Stripe") \
            + " " + d.level.map(lambda v: f"{v:g}")
        t = d.set_index("cond")[["fixed", "tuned", "oracle", "gain_dB", "frac_improved"]]
        t.columns = ["$\\lambda=1$", "Self-tuned", "Oracle", "Gain", "Improved (frac.)"]
        parts.append(fmt_table(t, "SURE-driven self-tuning of the threshold scale $\\lambda\\in\\{0.5,\\dots,1.5\\}$ "
                               "(blind noise level, no cycle spinning; PSNR in dB, 200 images). Oracle: best "
                               "$\\lambda$ chosen with the clean image.", "tab:selftune",
                               note="", bold=False).replace("Method &", "Condition &"))

    # ---- 5. classification --------------------------------------------------
    for f, title in [("cls_accuracy.csv", "classifier trained on clean images"),
                     ("clsfair_accuracy.csv", "classifier trained on denoised images (same denoiser for train and test)")]:
        p = R / f
        if p.exists():
            c = pd.read_csv(p)
            c["cond"] = c.noise.map({"awgn": "AWGN", "band": "Band", "pg": "P--G", "clean": "Clean"}) + " " + c.level.astype(str).str.replace(".0", "", regex=False)
            t = c[c.noise != "clean"].pivot_table(index="method", columns="cond", values="acc") * 100
            order = ["Proposed-MS-DS", "Band-OldPaper-WPTfull-Bayes", "PCA-DWT-ChenQian", "Band-FFDNet", "Noisy"]
            clean = c[c.noise == "clean"].acc
            note = DAG + (f" Clean-image accuracy: {100 * clean.iloc[0]:.1f}\\%." if len(clean) else "")
            parts.append(fmt_table(t.reindex([m for m in order if m in t.index]),
                                   f"Land-cover classification accuracy (\\%), 400 test images, {title}.",
                                   "tab:" + f.split("_")[0], digits=1, note=note,
                                   bold=(f == "cls_accuracy.csv")))

    parts = [x.replace("Full-WPT (BayesShrink)", "Full-WPT").replace("PCA+DWT (Chen--Qian)", "PCA+DWT [CQ]") for x in parts]
    hdr = "% AUTO-GENERATED by scripts/make_tables.py -- do not edit by hand.\n\n"
    appendix = ("tab:grey-nwpu", "tab:heavy-sam", "tab:heavy-ssim", "tab:sensitivity", "tab:ms-band", "tab:grey-eurosat", "tab:runtime",
                "tab:selftune", "tab:cls", "tab:ablation", "tab:clsfair", "tab:ms-light", "tab:selfassess", "tab:heavy-stats")
    main_p = [x for x in parts if not any(f"\\label{{{a}}}" in x for a in appendix)]
    app_p = [x for x in parts if x not in main_p]
    # two-column (SIVP, [iicol]) layout: wide tables span both columns, the rest fit one column
    wide = ("tab:heavy-stats", "tab:real", "tab:selfassess")
    fixed = []
    for x in main_p:
        if any(f"\\label{{{w}}}" in x for w in wide):
            x = x.replace("\\begin{table}", "\\begin{table*}").replace("\\end{table}", "\\end{table*}")
        else:
            x = (x.replace("\\begin{table}[t]\\centering\\small", "\\begin{table}[t]\\centering\\footnotesize\\setlength{\\tabcolsep}{3pt}")
                  .replace("Full-WPT (BayesShrink)", "Full-WPT").replace("PCA+DWT (Chen--Qian)", "PCA+DWT [CQ]")
                  .replace("\\quad w/o CS, w/o PCA (band-wise)", "\\quad w/o CS, w/o PCA"))
        fixed.append(x)
    main_p = fixed
    OUT.write_text(hdr + "\n".join(main_p), encoding="utf-8")
    (OUT.parent / "appendix_tables.tex").write_text(hdr + "\n".join(app_p), encoding="utf-8")
    print(f"wrote {OUT} ({len(main_p)} tables) + appendix_tables.tex ({len(app_p)} tables)")


if __name__ == "__main__":
    main()

