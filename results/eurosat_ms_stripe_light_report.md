# eurosat_ms_stripe_light_raw.csv  (noise: stripe, 400 images, 2 seeds)

## Mean PSNR by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|-------:|------:|
| Proposed-MS                 |  31.63 |  26.99 |  23.37 |  21.1  | 25.77 |
| PCA-DWT-ChenQian            |  31.12 |  26.53 |  23.16 |  21.1  | 25.48 |
| Band-NLM                    |  31.26 |  26.28 |  22.81 |  21.01 | 25.34 |
| PCA-noWhiten-Tree           |  31.15 |  26.35 |  22.64 |  20.32 | 25.11 |
| Proposed-MS-noCS            |  31.05 |  26.34 |  22.64 |  20.32 | 25.09 |
| Band-Tree-sure-bayes        |  31.01 |  25.65 |  21.78 |  19.54 | 24.49 |
| Band-OldPaper-WPTfull-Bayes |  30.9  |  25.62 |  21.75 |  19.49 | 24.44 |
| Noisy                       |  27.99 |  20.26 |  14.76 |  11.91 | 18.73 |

## Mean SSIM by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|-------:|------:|
| Proposed-MS                 |  0.918 |  0.809 |  0.67  |  0.56  | 0.739 |
| PCA-DWT-ChenQian            |  0.908 |  0.797 |  0.669 |  0.571 | 0.736 |
| Band-NLM                    |  0.919 |  0.795 |  0.637 |  0.53  | 0.72  |
| PCA-noWhiten-Tree           |  0.907 |  0.781 |  0.623 |  0.503 | 0.703 |
| Proposed-MS-noCS            |  0.906 |  0.78  |  0.623 |  0.504 | 0.703 |
| Band-Tree-sure-bayes        |  0.91  |  0.769 |  0.598 |  0.48  | 0.69  |
| Band-OldPaper-WPTfull-Bayes |  0.909 |  0.767 |  0.594 |  0.473 | 0.686 |
| Noisy                       |  0.788 |  0.483 |  0.252 |  0.155 | 0.419 |

## Mean SAM by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |    avg |
|:----------------------------|-------:|-------:|-------:|-------:|-------:|
| Band-NLM                    |  3.628 |  6.046 |  8.664 | 10.543 |  7.22  |
| Proposed-MS                 |  3.499 |  5.836 |  8.762 | 11.339 |  7.359 |
| PCA-DWT-ChenQian            |  3.696 |  6.093 |  8.851 | 11.18  |  7.455 |
| PCA-noWhiten-Tree           |  3.701 |  6.305 |  9.557 | 12.412 |  7.994 |
| Proposed-MS-noCS            |  3.742 |  6.307 |  9.553 | 12.41  |  8.003 |
| Band-Tree-sure-bayes        |  3.804 |  6.888 | 10.501 | 13.374 |  8.642 |
| Band-OldPaper-WPTfull-Bayes |  3.839 |  6.91  | 10.547 | 13.475 |  8.693 |
| Noisy                       |  5.569 | 13.018 | 22.824 | 29.726 | 17.784 |

## Proposed-MS vs others (PSNR difference, 95% bootstrap CI, d_z, Holm p)

|   level | vs                          |   mean_diff |   ci_lo |   ci_hi |     d_z |   p_holm |
|--------:|:----------------------------|------------:|--------:|--------:|--------:|---------:|
|      10 | Band-NLM                    |      0.3683 |  0.2977 |  0.4362 |  0.5197 |   0      |
|      10 | Band-OldPaper-WPTfull-Bayes |      0.7315 |  0.6787 |  0.7829 |  1.393  |   0      |
|      10 | Band-Tree-sure-bayes        |      0.6236 |  0.57   |  0.6758 |  1.1713 |   0      |
|      10 | PCA-DWT-ChenQian            |      0.5063 |  0.4835 |  0.5284 |  2.2291 |   0      |
|      10 | PCA-noWhiten-Tree           |      0.4835 |  0.4596 |  0.5059 |  2.0704 |   0      |
|      10 | Proposed-MS-noCS            |      0.5748 |  0.5676 |  0.5815 |  8.1861 |   0      |
|      25 | Band-NLM                    |      0.7105 |  0.6424 |  0.7776 |  1.0226 |   0      |
|      25 | Band-OldPaper-WPTfull-Bayes |      1.3731 |  1.3274 |  1.4179 |  3.0261 |   0      |
|      25 | Band-Tree-sure-bayes        |      1.3404 |  1.2942 |  1.3856 |  2.9292 |   0      |
|      25 | PCA-DWT-ChenQian            |      0.4567 |  0.4452 |  0.4683 |  3.8177 |   0      |
|      25 | PCA-noWhiten-Tree           |      0.6423 |  0.6315 |  0.6527 |  5.8976 |   0      |
|      25 | Proposed-MS-noCS            |      0.6476 |  0.6403 |  0.6549 |  8.7219 |   0      |
|      50 | Band-NLM                    |      0.5582 |  0.4797 |  0.6335 |  0.7147 |   0      |
|      50 | Band-OldPaper-WPTfull-Bayes |      1.6258 |  1.5884 |  1.662  |  4.4266 |   0      |
|      50 | Band-Tree-sure-bayes        |      1.5945 |  1.5573 |  1.6306 |  4.3383 |   0      |
|      50 | PCA-DWT-ChenQian            |      0.2124 |  0.1987 |  0.2262 |  1.5153 |   0      |
|      50 | PCA-noWhiten-Tree           |      0.7282 |  0.7183 |  0.7382 |  7.1323 |   0      |
|      50 | Proposed-MS-noCS            |      0.7298 |  0.7222 |  0.7375 |  9.4757 |   0      |
|      75 | Band-NLM                    |      0.0887 |  0.0129 |  0.1627 |  0.1177 |   0.0381 |
|      75 | Band-OldPaper-WPTfull-Bayes |      1.6104 |  1.5788 |  1.6404 |  5.2113 |   0      |
|      75 | Band-Tree-sure-bayes        |      1.559  |  1.5273 |  1.5893 |  5.0464 |   0      |
|      75 | PCA-DWT-ChenQian            |      0.0024 | -0.0114 |  0.0159 |  0.0176 |   0.7257 |
|      75 | PCA-noWhiten-Tree           |      0.778  |  0.7671 |  0.7892 |  6.9663 |   0      |
|      75 | Proposed-MS-noCS            |      0.7828 |  0.7754 |  0.7902 | 10.4451 |   0      |

## Mean runtime (ms / image; contended if run in parallel)

| method                      |   time_s |
|:----------------------------|---------:|
| Noisy                       |     0    |
| PCA-DWT-ChenQian            |    53.44 |
| Band-NLM                    |   202.32 |
| Proposed-MS-noCS            |   228.14 |
| Band-Tree-sure-bayes        |   232.58 |
| PCA-noWhiten-Tree           |   237.5  |
| Band-OldPaper-WPTfull-Bayes |   259.7  |
| Proposed-MS                 |  3668.86 |

## Noise-estimate check (level vs mean MAD estimate)

|   level |   sigma_hat |
|--------:|------------:|
|      10 |       11.21 |
|      25 |       25.68 |
|      50 |       50.4  |
|      75 |       75.27 |
