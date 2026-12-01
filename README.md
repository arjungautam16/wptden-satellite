# Self-assessing, sensor-noise-aware wavelet-packet denoising of multispectral satellite imagery

Code, per-image results and table/figure scripts for the paper

> A. Gautam, *Self-Assessing, Sensor-Noise-Aware Wavelet-Packet Denoising of Multispectral
> Satellite Imagery*, submitted to Signal, Image and Video Processing (2026).

The denoiser has four stages:
1. **Noise-calibrated destriping:** column-offset removal.
2. **Noise-adjusted PCA:** per-band noise whitening, followed by principal component analysis.
3. **Wavelet-packet denoising per component:** a SURE-selected wavelet-packet tree with BayesShrink and 4×4 cycle spinning.
4. **Poisson–Gaussian noise (optional):** handled with the generalised Anscombe transform.

Because every linear stage after whitening is orthogonal, the SURE of the whole pipeline has a
closed-form divergence. The denoiser therefore **predicts the PSNR of its own output** without a
clean reference.

## Layout
```
src/wptden/        library
  wavelets.py      SURE/entropy/DWT/full wavelet-packet trees, cycle spinning, multispectral
                   pipeline, whole-pipeline SURE (denoise_multispectral(..., return_risk=True))
  destripe.py      noise-calibrated column-offset correction
  noise.py         AWGN, band-dependent (Sentinel-2 SNR), Poisson-Gaussian, stripe noise; GAT
  fasthyde.py      FastHyDe re-implementation (subspace + BM3D on eigen-images)
  baselines.py     NLM, BM3D, median, Wiener, scikit-image BayesShrink
  deep.py          DnCNN / FFDNet (KAIR weights, downloaded on first use)
  metrics.py       PSNR, SSIM, SAM, paired tests (bootstrap CI, Cohen's d_z, Holm)
  data.py          EuroSAT loader (native 64x64), percentile stretch
scripts/           experiments (run_experiments.py, real_s2.py, sure_*.py, downstream_*.py)
                   and paper outputs (make_tables.py, make_figures.py)
tests/             unit tests (pytest)
results/           all raw per-image results used in the paper (CSV)
data/splits/       exact EuroSAT-MS train/test image lists
```

## Installation
Python 3.11 or later is needed. Tested with Python 3.13 on Windows and Linux.
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q tests
```

## Data
- **EuroSAT-MS** (13-band Sentinel-2, 64×64): available from https://zenodo.org/records/7711810.
  The following command downloads only the files of the split used in the paper, into
  `data/EuroSAT_MS_10c/{train,test}`: 2000 training and 400 test images, 10 classes.
  ```bash
  python scripts/fetch_eurosat_subset.py --n-test 40 --n-train 200 --out data/EuroSAT_MS_10c --seed 0
  ```
  The exact file lists are in `data/splits/`, so you can check that your split matches.
- **NWPU-RESISC45**: grey-level experiments, from the dataset authors.
- **Real Sentinel-2 L2A scenes**: `scripts/real_s2.py fetch` reads them directly from the public
  Element84 Earth Search catalogue (AWS Open Data); no account is needed. The selected scene
  identifiers are stored in `results/kaggle_real_*/real_s2_crops.csv`.

## Reproducing the paper
Every table and figure is generated from the CSV files in `results/`:
```bash
python scripts/make_tables.py    # -> paper/results_tables.tex, paper/appendix_tables.tex
python scripts/make_figures.py   # -> paper/figs/*.pdf (needs the EuroSAT test images for Fig. 3)
```

Re-running the experiments takes many CPU hours for BM3D, BM4D and FastHyDe. Use `--help` on
each script for all options. The main runs are:
```bash
# EuroSAT, heavy tier (100 images, all methods), one call per noise model
python scripts/run_experiments.py --data data/EuroSAT_MS_10c/test --kind ms --noise band \
    --levels 25 50 75 --per-class 10 --seeds 1 --deep --tag eurosat_ms_band_heavy
#   --noise awgn | stripe (levels 25 50 75); --noise pg (levels 1:5 4:10 10:20)
#   FastHyDe: add  --methods FastHyDe  (and FastHyDe-DS for stripe noise)

# EuroSAT, light tier (400 images, two noise seeds, wavelet methods and NLM)
python scripts/run_experiments.py --data data/EuroSAT_MS_10c/test --kind ms --noise band --seeds 2

# Self-assessment (whole-pipeline SURE) and noise-level sensitivity
python scripts/sure_validation.py && python scripts/sure_analysis.py
python scripts/sure_sigma_sensitivity.py

# Real native-resolution Sentinel-2 crops
python scripts/real_s2.py fetch
python scripts/real_s2.py run --noise band --levels 25 50
python scripts/real_s2.py run --noise stripe --levels 25 50

# Land-cover classification (clean-trained and matched protocols, seeds 0-2)
python scripts/downstream_classification.py --train data/EuroSAT_MS_10c/train --test data/EuroSAT_MS_10c/test
python scripts/downstream_fair.py --train data/EuroSAT_MS_10c/train --test data/EuroSAT_MS_10c/test --n-train 100 --epochs 20
```
Noise realisations are seeded per image (CRC32 of the image name, noise model and level), so
re-runs reproduce the same noisy inputs. Run times in the paper come from a separate run with
`--workers 1` on an otherwise idle machine (`results/runtime_ms_band_raw.csv`).

## Using the denoiser
```python
import numpy as np
from wptden.wavelets import TreeConfig, denoise_multispectral, mad_sigma, pipeline_sure_psnr
from wptden.destripe import destripe

cube = ...                                    # H x W x B array, values in [0, 255]
sig = np.array([mad_sigma(cube[..., b]) for b in range(cube.shape[-1])])
y = destripe(cube, sig)[0]                    # optional: only needed for stripe noise
cfg = TreeConfig(basis="sure", rule="bayes", cycle_spins=4)
est, risk = denoise_multispectral(y, cfg, sig, return_risk=True)
print("predicted PSNR:", pipeline_sure_psnr(risk, y.shape))   # reliable only with a calibrated sigma
```

## Licence
The code is released under the MIT licence (see `LICENSE`). The datasets keep their own licences.

## Citation
See `CITATION.cff`. Please cite the paper once it is published.
