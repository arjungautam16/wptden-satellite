"""Paper figures (vector PDF) from raw results + one visual example.

    python scripts/make_figures.py            # both figures
    python scripts/make_figures.py --no-visual
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
R, FIG = ROOT / "results", ROOT / "paper" / "figs"

INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
# Fixed categorical order (validated reference palette); markers/dashes = secondary encoding
SERIES = [
    ("Proposed-MS-DS", "Proposed-MS-DS", "#2a78d6", "o", "-"),
    ("Band-OldPaper-WPTfull-Bayes", "Full-WPT", "#eb6834", "s", "--"),
    ("BM4D-whitened", "BM4D", "#1baf7a", "^", "-"),
    ("Band-BM3D", "BM3D", "#eda100", "v", "-."),
    ("FastHyDe", "FastHyDe", "#8e5cd9", "P", "--"),
    ("Band-FFDNet", "FFDNet", "#e87ba4", "D", ":"),
    ("Band-DnCNN-blind", "DnCNN-blind", "#008300", "x", ":"),
]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 8, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False})


def fig_psnr_levels():
    panels = [("awgn", "kaggle_pg_awgn", "AWGN"), ("band", "kaggle_band_stripe", "Band-dependent"),
              ("pg", "kaggle_pg_awgn", "Poisson-Gaussian"), ("stripe", "kaggle_band_stripe", "Stripe")]
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.3), constrained_layout=True)
    for ax, (nz, d, title) in zip(axes, panels):
        df = pd.read_csv(R / d / f"eurosat_ms_{nz}_heavy_raw.csv")
        fh = R / f"eurosat_ms_{nz}_fh_raw.csv"
        if fh.exists():
            f = pd.read_csv(fh)
            df = pd.concat([df, f[f.method == "FastHyDe"]])
        df["level"] = df["level"].astype(str)
        if nz == "pg":
            order = ["1.0:5.0", "4.0:10.0", "10.0:20.0"]
            ticks = ["1:5", "4:10", "10:20"]
        else:
            order = ["25.0", "50.0", "75.0"]
            ticks = ["25", "50", "75"]
        m = df.groupby(["method", "level"]).psnr.mean()
        for key, lab, col, mk, ls in SERIES:
            if key in m.index.get_level_values(0):
                ax.plot(range(3), [m[(key, o)] for o in order], color=col, marker=mk, ls=ls,
                        lw=2 if key.startswith("Proposed") else 1.4, ms=4.5, label=lab)
        ax.set_xticks(range(3), ticks)
        ax.set_title(title, fontsize=8.5, color=INK)
        ax.set_xlabel(r"$(\alpha{:}\sigma_r)$" if nz == "pg" else r"$\sigma$")
        ax.grid(axis="y", color=GRID, lw=0.6)
    axes[0].set_ylabel("PSNR (dB)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="outside upper center", ncol=6, frameon=False, fontsize=7.5)
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "psnr_levels.pdf")
    print("wrote", FIG / "psnr_levels.pdf")


def rgb(cube):
    x = np.clip(cube[..., [3, 2, 1]], 0, 255) / 255.0       # B4, B3, B2
    return np.clip(x ** 0.8, 0, 1)


def fig_visual(image_class="Industrial"):
    from run_experiments import _sigma_hat, ms_methods
    from wptden.data import load_eurosat
    from wptden.metrics import psnr
    from wptden.noise import add_noise
    s = load_eurosat(ROOT / "data/EuroSAT_MS_10c/test", [image_class], 1, kind="ms")[0]
    ms = ms_methods("main", 4, deep=True)
    rows = [("band", 50.0, "Band-dependent, $\\bar\\sigma$=50"), ("stripe", 50.0, "Stripe, $\\sigma$=50")]
    cols = [("Noisy", None), ("Full-WPT", "Band-OldPaper-WPTfull-Bayes"), ("BM4D", "BM4D-whitened"),
            ("FFDNet", "Band-FFDNet"), ("Proposed-MS-DS", "Proposed-MS-DS")]
    fig, axes = plt.subplots(2, len(cols) + 1, figsize=(7.2, 2.75), constrained_layout=True)
    for r, (nz, lv, rtitle) in enumerate(rows):
        y, _ = add_noise(s.image, nz, lv, s.name, 0)
        sh = _sigma_hat("ms", y)
        axes[r, 0].imshow(rgb(s.image))
        axes[r, 0].set_title("Clean" if r == 0 else "", fontsize=7.5)
        axes[r, 0].set_ylabel(rtitle, fontsize=7.5)
        for c, (lab, key) in enumerate(cols, 1):
            est = y if key is None else ms[key](y, sh)[0]
            axes[r, c].imshow(rgb(est))
            axes[r, c].set_title(f"{lab}\n{psnr(s.image, np.clip(est, 0, 255)):.2f} dB", fontsize=7)
    for ax in axes.ravel():
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.savefig(FIG / "visual_example.pdf", dpi=300)
    print("wrote", FIG / "visual_example.pdf", "| image:", s.name)


def fig_selfassess():
    d = pd.read_csv(R / "surevalid_raw.csv")
    d = d[d.variant == "A_sure_cs_known"]
    fig, ax = plt.subplots(figsize=(3.4, 3.0), constrained_layout=True)
    for (nz, lab, col, mk) in [("awgn", "AWGN", "#2a78d6", "o"), ("band", "Band-dependent", "#eb6834", "s"),
                               ("stripe", "Stripe (destriped)", "#1baf7a", "^")]:
        g = d[d.noise == nz]
        ax.scatter(g.true_psnr, g.pred_psnr, s=6, color=col, marker=mk, alpha=0.6, lw=0, label=lab)
    lo, hi = d[["true_psnr", "pred_psnr"]].min().min() - 0.5, d[["true_psnr", "pred_psnr"]].max().max() + 0.5
    ax.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls="--")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ax.set_xlabel("True PSNR (dB)"); ax.set_ylabel("Predicted PSNR (dB), no clean image")
    ax.grid(color=GRID, lw=0.6)
    ax.legend(frameon=False, fontsize=7, markerscale=2)
    fig.savefig(FIG / "selfassess_scatter.pdf")
    print("wrote", FIG / "selfassess_scatter.pdf")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--no-visual", action="store_true")
    a.add_argument("--image-class", default="Industrial")
    args = a.parse_args()
    fig_psnr_levels()
    fig_selfassess()
    if not args.no_visual:
        fig_visual(args.image_class)
