# eurosat_ms_stripe_heavy_raw.csv  (noise: stripe, 100 images, 1 seeds)

## Mean PSNR by noise level

| method                      |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|------:|
| Proposed-MS-DS              |  27.43 |  24.16 |  22.15 | 24.58 |
| BM4D-whitened               |  27.45 |  24.03 |  22.01 | 24.5  |
| Band-FFDNet                 |  27.84 |  23.78 |  21.55 | 24.39 |
| Band-BM3D                   |  27.15 |  23.34 |  21.21 | 23.9  |
| Proposed-MS                 |  27.03 |  23.37 |  21.17 | 23.85 |
| PCA-DWT-ChenQian            |  26.56 |  23.16 |  21.14 | 23.62 |
| Band-NLM                    |  26.3  |  22.83 |  21.04 | 23.39 |
| Proposed-MS-noCS            |  26.38 |  22.65 |  20.39 | 23.14 |
| PCA-noWhiten-Tree           |  26.37 |  22.64 |  20.38 | 23.13 |
| Band-DnCNN-blind            |  27.83 |  23.71 |  17.8  | 23.11 |
| Band-Tree-sure-bayes        |  25.66 |  21.78 |  19.59 | 22.34 |
| Band-OldPaper-WPTfull-Bayes |  25.63 |  21.74 |  19.54 | 22.3  |
| Noisy                       |  20.26 |  14.77 |  11.92 | 15.65 |

## Mean SSIM by noise level

| method                      |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|------:|
| Band-FFDNet                 |  0.857 |  0.717 |  0.616 | 0.73  |
| Proposed-MS-DS              |  0.826 |  0.717 |  0.628 | 0.724 |
| BM4D-whitened               |  0.83  |  0.708 |  0.617 | 0.719 |
| Band-BM3D                   |  0.833 |  0.69  |  0.59  | 0.704 |
| Proposed-MS                 |  0.807 |  0.665 |  0.56  | 0.677 |
| PCA-DWT-ChenQian            |  0.794 |  0.664 |  0.568 | 0.675 |
| Band-NLM                    |  0.792 |  0.631 |  0.525 | 0.65  |
| Band-DnCNN-blind            |  0.855 |  0.711 |  0.369 | 0.645 |
| Proposed-MS-noCS            |  0.778 |  0.619 |  0.504 | 0.634 |
| PCA-noWhiten-Tree           |  0.778 |  0.618 |  0.502 | 0.633 |
| Band-Tree-sure-bayes        |  0.767 |  0.594 |  0.479 | 0.613 |
| Band-OldPaper-WPTfull-Bayes |  0.765 |  0.589 |  0.472 | 0.609 |
| Noisy                       |  0.48  |  0.25  |  0.154 | 0.295 |

## Mean SAM by noise level

| method                      |   25.0 |   50.0 |   75.0 |    avg |
|:----------------------------|-------:|-------:|-------:|-------:|
| Proposed-MS-DS              |  5.571 |  8.008 | 10.076 |  7.885 |
| BM4D-whitened               |  5.673 |  8.291 | 10.419 |  8.128 |
| Band-FFDNet                 |  5.401 |  8.423 | 10.731 |  8.185 |
| Band-NLM                    |  6.11  |  8.743 | 10.633 |  8.495 |
| Band-BM3D                   |  5.858 |  8.827 | 11.106 |  8.597 |
| Proposed-MS                 |  5.883 |  8.872 | 11.383 |  8.713 |
| PCA-DWT-ChenQian            |  6.146 |  8.951 | 11.272 |  8.79  |
| Proposed-MS-noCS            |  6.36  |  9.65  | 12.465 |  9.492 |
| PCA-noWhiten-Tree           |  6.363 |  9.663 | 12.476 |  9.501 |
| Band-DnCNN-blind            |  5.438 |  8.492 | 16.594 | 10.174 |
| Band-Tree-sure-bayes        |  6.967 | 10.623 | 13.472 | 10.354 |
| Band-OldPaper-WPTfull-Bayes |  6.987 | 10.673 | 13.577 | 10.413 |
| Noisy                       | 13.144 | 22.982 | 29.887 | 22.004 |

## Proposed-MS-DS vs others (PSNR difference, 95% bootstrap CI, d_z, Holm p)

|   level | vs                          |   mean_diff |   ci_lo |   ci_hi |     d_z |   p_holm |
|--------:|:----------------------------|------------:|--------:|--------:|--------:|---------:|
|      25 | BM4D-whitened               |     -0.0208 | -0.1099 |  0.063  | -0.0475 |   0.636  |
|      25 | Band-BM3D                   |      0.2807 |  0.1986 |  0.3611 |  0.6779 |   0      |
|      25 | Band-DnCNN-blind            |     -0.3941 | -0.4813 | -0.307  | -0.8858 |   0      |
|      25 | Band-FFDNet                 |     -0.4055 | -0.4965 | -0.3156 | -0.8778 |   0      |
|      25 | Band-NLM                    |      1.1332 |  1.0114 |  1.2504 |  1.8359 |   0      |
|      25 | Band-OldPaper-WPTfull-Bayes |      1.8011 |  1.6893 |  1.9102 |  3.1845 |   0      |
|      25 | Band-Tree-sure-bayes        |      1.7701 |  1.6582 |  1.8796 |  3.1081 |   0      |
|      25 | PCA-DWT-ChenQian            |      0.8736 |  0.8472 |  0.8991 |  6.5465 |   0      |
|      25 | PCA-noWhiten-Tree           |      1.0602 |  1.0213 |  1.0979 |  5.3481 |   0      |
|      25 | Proposed-MS                 |      0.4041 |  0.377  |  0.4307 |  2.9345 |   0      |
|      25 | Proposed-MS-noCS            |      1.0559 |  1.0185 |  1.0923 |  5.5943 |   0      |
|      50 | BM4D-whitened               |      0.1347 |  0.0569 |  0.2092 |  0.3478 |   0.0008 |
|      50 | Band-BM3D                   |      0.8234 |  0.7338 |  0.9139 |  1.783  |   0      |
|      50 | Band-DnCNN-blind            |      0.4584 |  0.3575 |  0.5587 |  0.8808 |   0      |
|      50 | Band-FFDNet                 |      0.3832 |  0.2851 |  0.4801 |  0.763  |   0      |
|      50 | Band-NLM                    |      1.3342 |  1.1966 |  1.4723 |  1.8896 |   0      |
|      50 | Band-OldPaper-WPTfull-Bayes |      2.4213 |  2.3124 |  2.5239 |  4.4379 |   0      |
|      50 | Band-Tree-sure-bayes        |      2.3884 |  2.2798 |  2.4908 |  4.375  |   0      |
|      50 | PCA-DWT-ChenQian            |      1.003  |  0.9678 |  1.0383 |  5.6399 |   0      |
|      50 | PCA-noWhiten-Tree           |      1.5239 |  1.4668 |  1.5803 |  5.2838 |   0      |
|      50 | Proposed-MS                 |      0.7998 |  0.7496 |  0.8502 |  3.1558 |   0      |
|      50 | Proposed-MS-noCS            |      1.5143 |  1.4574 |  1.5709 |  5.2939 |   0      |
|      75 | BM4D-whitened               |      0.1429 |  0.0822 |  0.2028 |  0.4651 |   0      |
|      75 | Band-BM3D                   |      0.9428 |  0.8588 |  1.0272 |  2.2015 |   0      |
|      75 | Band-DnCNN-blind            |      4.3524 |  4.2352 |  4.4614 |  7.4799 |   0      |
|      75 | Band-FFDNet                 |      0.6036 |  0.5123 |  0.6938 |  1.2724 |   0      |
|      75 | Band-NLM                    |      1.1134 |  0.9891 |  1.24   |  1.7311 |   0      |
|      75 | Band-OldPaper-WPTfull-Bayes |      2.6139 |  2.5163 |  2.7067 |  5.3643 |   0      |
|      75 | Band-Tree-sure-bayes        |      2.5592 |  2.4626 |  2.6527 |  5.252  |   0      |
|      75 | PCA-DWT-ChenQian            |      1.0119 |  0.971  |  1.0522 |  4.802  |   0      |
|      75 | PCA-noWhiten-Tree           |      1.766  |  1.7053 |  1.8262 |  5.6178 |   0      |
|      75 | Proposed-MS                 |      0.9835 |  0.9299 |  1.0375 |  3.5223 |   0      |
|      75 | Proposed-MS-noCS            |      1.764  |  1.7057 |  1.8218 |  5.8594 |   0      |

## Mean runtime (ms / image; contended if run in parallel)

| method                      |   time_s |
|:----------------------------|---------:|
| Noisy                       |     0    |
| PCA-DWT-ChenQian            |    95.26 |
| Proposed-MS-noCS            |   294.47 |
| Band-Tree-sure-bayes        |   359.29 |
| PCA-noWhiten-Tree           |   361.17 |
| Band-OldPaper-WPTfull-Bayes |   412.09 |
| Band-NLM                    |   554.23 |
| Band-FFDNet                 |   754.31 |
| Band-DnCNN-blind            |  2828.1  |
| Proposed-MS                 |  4467.05 |
| Proposed-MS-DS              |  4568.52 |
| BM4D-whitened               | 28590.1  |
| Band-BM3D                   | 30836.3  |

## Noise-estimate check (level vs mean MAD estimate)

|   level |   sigma_hat |
|--------:|------------:|
|      25 |       25.65 |
|      50 |       50.44 |
|      75 |       75.29 |
