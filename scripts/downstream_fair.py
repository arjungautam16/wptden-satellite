"""Fair downstream protocol: train-on-denoised, test-on-denoised.

For every noise condition and every denoiser D, the classifier is trained on
D(noisy training images) and tested on D(noisy test images), i.e. the
deployment setting in which the same pre-processing is applied to both splits.
Training noise uses seed 1, test noise seed 0 (same test noise as the
clean-trained protocol in downstream_classification.py).

Processed one condition at a time to fit in 8 GB RAM; results are
checkpointed after each condition.

    python scripts/downstream_fair.py --train data/EuroSAT_MS_10c/train \
        --test data/EuroSAT_MS_10c/test --n-train 100 --tag clsfair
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
sys.path.insert(0, str(ROOT / "scripts"))

from downstream_classification import (CONDITIONS, METHODS, REF, denoise_job,  # noqa: E402
                                       mcnemar_exact)
from wptden.data import load_eurosat  # noqa: E402


def denoise_split(samples, cond_id, noise, level, seed, workers):
    jobs = [(cond_id, i, s, noise, level, seed) for i, s in enumerate(samples)]
    store = {}
    with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as ex:
        for k, (_, i, out) in enumerate(ex.map(denoise_job, jobs, chunksize=2), 1):
            for m, cube in out.items():
                store.setdefault(m, [None] * len(samples))[i] = cube.astype(np.float16)
            if k % max(1, len(jobs) // 10) == 0 or k == len(jobs):
                print(f"    denoised {k}/{len(jobs)}", flush=True)
    return store


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--train", type=Path, required=True)
    p.add_argument("--test", type=Path, required=True)
    p.add_argument("--n-train", type=int, default=100, help="training images per class")
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--tag", default="clsfair")
    p.add_argument("--seed", type=int, default=0, help="classifier training seed")
    p.add_argument("--cache", type=Path, default=None, help="reuse denoised images from this cache dir")
    a = p.parse_args()

    tr = load_eurosat(a.train, None, a.n_train, kind="ms")
    te = load_eurosat(a.test, None, 10**6, kind="ms")
    classes = sorted({s.label for s in tr})
    cid = {c: i for i, c in enumerate(classes)}
    ytr_np = np.array([cid[s.label] for s in tr])
    yte = np.array([cid[s.label] for s in te])
    print(f"train {len(tr)} / test {len(te)} images, {len(classes)} classes", flush=True)

    rows, sig = [], []
    out_acc = ROOT / "results" / f"{a.tag}_accuracy.csv"
    out_sig = ROOT / "results" / f"{a.tag}_mcnemar.csv"
    cache = a.cache or ROOT / "results" / f"{a.tag}_cache"
    cache.mkdir(exist_ok=True)
    done = set()
    if out_acc.exists():                       # resume: keep finished conditions
        prev = pd.read_csv(out_acc)
        rows = prev.to_dict("records")
        done = set(zip(prev.noise, prev.level.astype(str)))
        if out_sig.exists():
            sig = pd.read_csv(out_sig).to_dict("records")
    for c, (n, L) in enumerate(CONDITIONS):
        lvl = f"{L[0]}:{L[1]}" if n == "pg" else L
        if (n, str(lvl)) in done:
            print(f"\n== condition {n} {lvl}: already done, skipped", flush=True)
            continue
        print(f"\n== condition {n} {lvl}", flush=True)
        splits = {}
        for name, samples, seed in [("train", tr, 1), ("test", te, 0)]:
            f = cache / f"c{c}_{name}.npz"
            if f.exists():                     # resume: reuse denoised images
                z = np.load(f)
                splits[name] = {m: list(z[m]) for m in z.files}
                print(f"  loaded cached {name} split", flush=True)
            else:
                splits[name] = denoise_split(samples, c, n, L, seed, a.workers)
                np.savez(f, **{m: np.stack(v) for m, v in splits[name].items()})
        st_tr, st_te = splits["train"], splits["test"]

        import torch
        from downstream_classification import predict, to_tensor, train
        ytr = torch.tensor(ytr_np)
        correct = {}
        for m in ["Noisy", *METHODS]:
            print(f"  train on {m}", flush=True)
            net = train(to_tensor([x.astype(np.float32) for x in st_tr[m]]), ytr, len(classes), a.epochs,
                        seed=a.seed)
            correct[m] = predict(net, [x.astype(np.float32) for x in st_te[m]]) == yte
            rows.append({"noise": n, "level": lvl, "method": m, "acc": float(correct[m].mean())})
            print(f"  {m}: acc {correct[m].mean():.3f}", flush=True)
        for m, ok in correct.items():
            if m != REF:
                sig.append({"noise": n, "level": lvl, "vs": m,
                            "p_mcnemar": mcnemar_exact(correct[REF], ok)})
        pd.DataFrame(rows).to_csv(out_acc, index=False)               # checkpoint
        pd.DataFrame(sig).to_csv(out_sig, index=False)
        del st_tr, st_te, splits

    res = pd.DataFrame(rows)
    print("\n" + res.pivot_table(index="method", columns=["noise", "level"], values="acc")
          .round(3).to_markdown())
    print(f"\nwrote {out_acc}")


if __name__ == "__main__":
    main()
