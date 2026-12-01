"""Downstream test: does denoising restore land-cover classification accuracy?

1. Train a small CNN on CLEAN 13-band EuroSAT-MS training images (CPU).
2. On the disjoint test split, classify clean, noisy and denoised images for
   several noise models / levels and denoisers.
3. Report accuracy per condition and an exact McNemar test vs. Proposed-MS.

    python scripts/downstream_classification.py --train data/EuroSAT_MS_10c/train \
        --test data/EuroSAT_MS_10c/test --tag cls
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from wptden.data import load_eurosat  # noqa: E402
from wptden.metrics import PEAK  # noqa: E402
from wptden.noise import add_noise, gat, inverse_gat  # noqa: E402

CONDITIONS = [("awgn", 25.0), ("awgn", 50.0), ("band", 50.0), ("pg", (4.0, 10.0))]
# BM4D omitted here: ~28 s/image x 1600 jobs made the run exceed 12 h on Kaggle.
METHODS = ["Proposed-MS-DS", "PCA-DWT-ChenQian", "Band-OldPaper-WPTfull-Bayes",
           "Band-FFDNet"]   # Band-BM3D likewise omitted (~30 s/image)
REF = METHODS[0]


def make_net(n_bands, n_classes):
    import torch.nn as nn

    def block(i, o):
        return nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(True),
                             nn.Conv2d(o, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(True),
                             nn.MaxPool2d(2))
    return nn.Sequential(block(n_bands, 32), block(32, 64), block(64, 128),
                         nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3),
                         nn.Linear(128, n_classes))


def to_tensor(cubes):
    import torch
    x = np.stack(cubes).astype(np.float32) / PEAK
    return torch.from_numpy(np.moveaxis(x, -1, 1).copy())


def train(xtr, ytr, n_classes, epochs, seed=0):
    import torch
    torch.manual_seed(seed)
    net = make_net(xtr.shape[1], n_classes)
    opt = torch.optim.Adam(net.parameters(), 1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    lossf = torch.nn.CrossEntropyLoss()
    g = torch.Generator().manual_seed(seed)
    for ep in range(epochs):
        net.train()
        perm = torch.randperm(len(xtr), generator=g)
        tot = 0.0
        for i in range(0, len(xtr), 64):
            idx = perm[i:i + 64]
            xb, yb = xtr[idx], ytr[idx]
            if torch.rand(1, generator=g) < 0.5:
                xb = xb.flip(3)
            xb = torch.rot90(xb, int(torch.randint(0, 4, (1,), generator=g)), (2, 3))
            opt.zero_grad()
            loss = lossf(net(xb), yb)
            loss.backward()
            opt.step()
            tot += loss.item() * len(idx)
        sched.step()
        print(f"  epoch {ep + 1}/{epochs} loss {tot / len(xtr):.3f}", flush=True)
    return net.eval()


def predict(net, cubes):
    import torch
    with torch.no_grad():
        return net(to_tensor(cubes)).argmax(1).numpy()


def denoise_job(job):
    """Return (cond_id, image index, {method: denoised cube, 'Noisy': noisy})."""
    from run_experiments import _sigma_hat, ms_methods
    cid, i, sample, noise, level, seed = job
    noisy, _ = add_noise(sample.image, noise, level, sample.name, seed)
    if noise == "pg":
        alpha, sr = level
        k = PEAK / gat(np.array(PEAK), alpha, sr)
        fwd = lambda z: gat(z, alpha, sr) * k            # noqa: E731
        inv = lambda d: inverse_gat(d / k, alpha, sr)    # noqa: E731
    else:
        fwd = inv = (lambda z: z)
    y = fwd(noisy)
    s = _sigma_hat("ms", y)
    ms = ms_methods("main", 4, deep=True)
    out = {"Noisy": np.clip(noisy, 0, PEAK)}
    for m in METHODS:
        out[m] = np.clip(inv(ms[m](y, s)[0]), 0, PEAK)
    return cid, i, out


def mcnemar_exact(a_correct, b_correct):
    from scipy.stats import binomtest
    b = int(np.sum(a_correct & ~b_correct))
    c = int(np.sum(~a_correct & b_correct))
    return float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--train", type=Path, required=True)
    p.add_argument("--test", type=Path, required=True)
    p.add_argument("--epochs", type=int, default=30)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--tag", default="cls")
    p.add_argument("--seed", type=int, default=0, help="classifier training seed")
    p.add_argument("--cache", type=Path, default=None, help="cache file (.npz) for denoised test cubes")
    a = p.parse_args()

    tr = load_eurosat(a.train, None, 10**6, kind="ms")
    te = load_eurosat(a.test, None, 10**6, kind="ms")
    classes = sorted({s.label for s in tr})
    cid = {c: i for i, c in enumerate(classes)}
    print(f"train {len(tr)} / test {len(te)} images, {len(classes)} classes", flush=True)

    # 1) Denoise FIRST, in 'spawn' workers, before torch is initialised in this
    #    process (fork after torch thread start-up can hang the pool on Linux).
    import multiprocessing as mp
    jobs = [(c, i, s, n, L, 0) for c, (n, L) in enumerate(CONDITIONS) for i, s in enumerate(te)]
    store = {}
    if a.cache and a.cache.exists():
        z = np.load(a.cache)
        store = {(int(k.split("|")[0]), k.split("|")[1]): list(z[k].astype(np.float32)) for k in z.files}
        print(f"loaded cached denoised cubes from {a.cache}", flush=True)
    else:
        with ProcessPoolExecutor(max_workers=a.workers, mp_context=mp.get_context("spawn")) as ex:
            for k, (c, i, out) in enumerate(ex.map(denoise_job, jobs, chunksize=2), 1):
                for m, cube in out.items():
                    store.setdefault((c, m), [None] * len(te))[i] = cube.astype(np.float32)
                if k % max(1, len(jobs) // 40) == 0 or k == len(jobs):
                    print(f"  denoised {k}/{len(jobs)}", flush=True)
        if a.cache:
            np.savez(a.cache, **{f"{c}|{m}": np.stack(v).astype(np.float16) for (c, m), v in store.items()})

    # 2) Train (or load) the classifier on clean training images
    import torch
    model_path = ROOT / "models" / f"{a.tag}_cnn.pt"
    xtr = to_tensor([s.image for s in tr])
    ytr = torch.tensor([cid[s.label] for s in tr])
    if model_path.exists():
        net = make_net(xtr.shape[1], len(classes))
        net.load_state_dict(torch.load(model_path, weights_only=True))
        net.eval()
    else:
        net = train(xtr, ytr, len(classes), a.epochs, seed=a.seed)
        model_path.parent.mkdir(exist_ok=True)
        torch.save(net.state_dict(), model_path)

    yte = np.array([cid[s.label] for s in te])
    rows = [{"noise": "clean", "level": "-", "method": "Clean",
             "acc": float(np.mean(predict(net, [s.image for s in te]) == yte))}]
    print(f"clean accuracy {rows[0]['acc']:.3f}", flush=True)

    sig = []
    for c, (n, L) in enumerate(CONDITIONS):
        lvl = f"{L[0]}:{L[1]}" if n == "pg" else L
        correct = {m: predict(net, store[(c, m)]) == yte for m in ["Noisy", *METHODS]}
        for m, ok in correct.items():
            rows.append({"noise": n, "level": lvl, "method": m, "acc": float(ok.mean())})
            if m != REF:
                sig.append({"noise": n, "level": lvl, "vs": m,
                            "p_mcnemar": mcnemar_exact(correct[REF], ok)})

    res = pd.DataFrame(rows)
    out = ROOT / "results" / f"{a.tag}_accuracy.csv"
    res.to_csv(out, index=False)
    pd.DataFrame(sig).to_csv(ROOT / "results" / f"{a.tag}_mcnemar.csv", index=False)
    print("\n" + res.pivot_table(index="method", columns=["noise", "level"], values="acc")
          .round(3).to_markdown())
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
