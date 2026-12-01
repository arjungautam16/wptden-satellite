"""Fetch a reproducible subset of EuroSAT-MS without downloading the 2 GB zip.

Reads the remote zip's central directory with HTTP range requests and pulls
only the chosen .tif members.

    python scripts/fetch_eurosat_subset.py --per-class 20 --out data/EuroSAT_MS
"""
from __future__ import annotations

import argparse
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np

URL = "https://zenodo.org/api/records/7711810/files/EuroSAT_MS.zip/content"
CLASSES = ["AnnualCrop", "Forest", "HerbaceousVegetation", "Industrial", "River"]


class HttpRangeFile(io.RawIOBase):
    def __init__(self, url, block=1 << 20):
        self.url, self.block, self.pos, self.cache = url, block, 0, {}
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req) as r:
            self.size = int(r.headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = {0: off, 1: self.pos + off, 2: self.size + off}[whence]
        return self.pos

    def _block(self, i):
        if i not in self.cache:
            lo = i * self.block
            hi = min(lo + self.block, self.size) - 1
            req = urllib.request.Request(self.url, headers={"Range": f"bytes={lo}-{hi}"})
            with urllib.request.urlopen(req) as r:
                if r.status != 206:
                    raise IOError(f"server ignored range request (HTTP {r.status})")
                self.cache[i] = r.read()
            if len(self.cache) > 64:
                self.cache.pop(next(iter(self.cache)))
        return self.cache[i]

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = max(0, min(n, self.size - self.pos))
        out = bytearray()
        while n > 0:
            i, off = divmod(self.pos, self.block)
            chunk = self._block(i)[off: off + n]
            out += chunk
            self.pos += len(chunk)
            n -= len(chunk)
        return bytes(out)

    def readinto(self, b):
        data = self.read(len(b))
        b[: len(data)] = data
        return len(data)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--per-class", type=int, default=20)
    p.add_argument("--classes", nargs="*", default=CLASSES, help="empty list -> all 10 classes")
    p.add_argument("--n-test", type=int, default=None, help="split mode: test images per class")
    p.add_argument("--n-train", type=int, default=0, help="split mode: train images per class")
    p.add_argument("--out", type=Path, default=Path("data/EuroSAT_MS"))
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--zip", type=Path, default=None, help="use a local EuroSAT_MS.zip instead of HTTP")
    a = p.parse_args()

    f = open(a.zip, "rb") if a.zip else HttpRangeFile(URL, block=256 << 10)
    z = zipfile.ZipFile(f)
    names = [n for n in z.namelist() if n.lower().endswith(".tif")]
    print(f"{len(names)} tif members in {'local' if a.zip else 'remote'} zip")
    rng = np.random.default_rng(a.seed)
    classes = a.classes or sorted({Path(n).parent.name for n in names})
    for c in classes:
        members = sorted(n for n in names if Path(n).parent.name == c)
        if not members:
            print(f"  ! no members for class {c}")
            continue
        if a.n_test is None:   # simple mode: one folder per class
            pick = rng.choice(len(members), size=min(a.per_class, len(members)), replace=False)
            splits = {"": sorted(pick)}
        else:                  # disjoint test / train split
            perm = rng.permutation(len(members))[: a.n_test + a.n_train]
            splits = {"test": sorted(perm[: a.n_test]), "train": sorted(perm[a.n_test:])}
        for split, idx in splits.items():
            dst = (a.out / split / c) if split else (a.out / c)
            dst.mkdir(parents=True, exist_ok=True)
            for i in idx:
                m = members[i]
                target = dst / Path(m).name
                if not target.exists():
                    target.write_bytes(z.read(m))
            print(f"  {c}/{split or '.'}: {len(idx)} files -> {dst}", flush=True)


if __name__ == "__main__":
    main()
