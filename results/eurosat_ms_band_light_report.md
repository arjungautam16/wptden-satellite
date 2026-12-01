# eurosat_ms_band_light_raw.csv  (noise: band, 400 images, 2 seeds)

## Mean PSNR by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|-------:|------:|
| Proposed-MS                 |  32.35 |  28.12 |  24.96 |  23.08 | 27.13 |
| Proposed-MS-noCS            |  31.72 |  27.37 |  24.08 |  22.11 | 26.32 |
| Band-NLM                    |  32.08 |  27    |  23.52 |  21.75 | 26.09 |
| Band-Tree-sure-bayes        |  32.03 |  26.85 |  23.13 |  21.1  | 25.78 |
| Band-OldPaper-WPTfull-Bayes |  31.9  |  26.81 |  23.1  |  21.04 | 25.71 |
| PCA-DWT-ChenQian            |  30.96 |  26.37 |  23.16 |  21.26 | 25.44 |
| PCA-noWhiten-Tree           |  31.1  |  26.45 |  23.1  |  21.07 | 25.43 |
| Noisy                       |  27.75 |  20.11 |  14.83 |  12.17 | 18.71 |

## Mean SSIM by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|-------:|------:|
| Proposed-MS                 |  0.925 |  0.841 |  0.748 |  0.679 | 0.798 |
| Proposed-MS-noCS            |  0.913 |  0.812 |  0.698 |  0.614 | 0.76  |
| Band-Tree-sure-bayes        |  0.926 |  0.818 |  0.685 |  0.589 | 0.754 |
| Band-OldPaper-WPTfull-Bayes |  0.925 |  0.815 |  0.679 |  0.58  | 0.75  |
| Band-NLM                    |  0.926 |  0.815 |  0.667 |  0.566 | 0.744 |
| PCA-DWT-ChenQian            |  0.904 |  0.797 |  0.678 |  0.591 | 0.743 |
| PCA-noWhiten-Tree           |  0.906 |  0.793 |  0.661 |  0.561 | 0.73  |
| Noisy                       |  0.791 |  0.514 |  0.296 |  0.195 | 0.449 |

## Mean SAM by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |    avg |
|:----------------------------|-------:|-------:|-------:|-------:|-------:|
| Proposed-MS                 |  3.224 |  5.097 |  7.229 |  8.944 |  6.123 |
| Band-NLM                    |  3.337 |  5.613 |  8     |  9.622 |  6.643 |
| Proposed-MS-noCS            |  3.473 |  5.574 |  8.015 |  9.992 |  6.763 |
| PCA-DWT-ChenQian            |  3.726 |  6.09  |  8.53  | 10.443 |  7.197 |
| Band-Tree-sure-bayes        |  3.374 |  5.946 |  8.836 | 10.951 |  7.277 |
| Band-OldPaper-WPTfull-Bayes |  3.41  |  5.968 |  8.888 | 11.06  |  7.332 |
| PCA-noWhiten-Tree           |  3.68  |  6.107 |  8.725 | 10.859 |  7.343 |
| Noisy                       |  5.644 | 13.071 | 22.519 | 28.978 | 17.553 |

## Proposed-MS vs others (PSNR difference, 95% bootstrap CI, d_z, Holm p)

|   level | vs                          |   mean_diff |   ci_lo |   ci_hi |    d_z |   p_holm |
|--------:|:----------------------------|------------:|--------:|--------:|-------:|---------:|
|      10 | Band-NLM                    |      0.2739 |  0.2077 |  0.3415 | 0.4038 |        0 |
|      10 | Band-OldPaper-WPTfull-Bayes |      0.4506 |  0.3902 |  0.5112 | 0.7334 |        0 |
|      10 | Band-Tree-sure-bayes        |      0.328  |  0.2662 |  0.3902 | 0.5214 |        0 |
|      10 | PCA-DWT-ChenQian            |      1.3895 |  1.3527 |  1.4244 | 3.8448 |        0 |
|      10 | PCA-noWhiten-Tree           |      1.2522 |  1.2156 |  1.288  | 3.4063 |        0 |
|      10 | Proposed-MS-noCS            |      0.6346 |  0.626  |  0.6429 | 7.4248 |        0 |
|      25 | Band-NLM                    |      1.1208 |  1.063  |  1.1767 | 1.904  |        0 |
|      25 | Band-OldPaper-WPTfull-Bayes |      1.3111 |  1.2483 |  1.3753 | 2.0396 |        0 |
|      25 | Band-Tree-sure-bayes        |      1.2764 |  1.2127 |  1.3415 | 1.9657 |        0 |
|      25 | PCA-DWT-ChenQian            |      1.7503 |  1.7189 |  1.7811 | 5.5194 |        0 |
|      25 | PCA-noWhiten-Tree           |      1.6768 |  1.646  |  1.707  | 5.3499 |        0 |
|      25 | Proposed-MS-noCS            |      0.7548 |  0.7448 |  0.7646 | 7.5018 |        0 |
|      50 | Band-NLM                    |      1.4441 |  1.3764 |  1.5109 | 2.0824 |        0 |
|      50 | Band-OldPaper-WPTfull-Bayes |      1.8616 |  1.8046 |  1.9184 | 3.2171 |        0 |
|      50 | Band-Tree-sure-bayes        |      1.828  |  1.7703 |  1.8853 | 3.1357 |        0 |
|      50 | PCA-DWT-ChenQian            |      1.8029 |  1.7672 |  1.8382 | 5.0193 |        0 |
|      50 | PCA-noWhiten-Tree           |      1.8602 |  1.8235 |  1.8962 | 5.0407 |        0 |
|      50 | Proposed-MS-noCS            |      0.8831 |  0.8716 |  0.8946 | 7.6167 |        0 |
|      75 | Band-NLM                    |      1.332  |  1.2609 |  1.4011 | 1.869  |        0 |
|      75 | Band-OldPaper-WPTfull-Bayes |      2.034  |  1.9833 |  2.0849 | 3.9986 |        0 |
|      75 | Band-Tree-sure-bayes        |      1.975  |  1.9239 |  2.0257 | 3.8842 |        0 |
|      75 | PCA-DWT-ChenQian            |      1.8151 |  1.775  |  1.8537 | 4.5653 |        0 |
|      75 | PCA-noWhiten-Tree           |      2.0067 |  1.9656 |  2.0464 | 4.9266 |        0 |
|      75 | Proposed-MS-noCS            |      0.9663 |  0.9538 |  0.979  | 7.7271 |        0 |

## Mean runtime (ms / image; contended if run in parallel)

| method                      |   time_s |
|:----------------------------|---------:|
| Noisy                       |     0    |
| PCA-DWT-ChenQian            |    34.01 |
| Band-NLM                    |   137.04 |
| Proposed-MS-noCS            |   142.54 |
| Band-Tree-sure-bayes        |   143.77 |
| PCA-noWhiten-Tree           |   149.29 |
| Band-OldPaper-WPTfull-Bayes |   163.97 |
| Proposed-MS                 |  2272.86 |

## Noise-estimate check (level vs mean MAD estimate)

|   level |   sigma_hat |
|--------:|------------:|
|      10 |       11.42 |
|      25 |       25.9  |
|      50 |       50.55 |
|      75 |       75.4  |
