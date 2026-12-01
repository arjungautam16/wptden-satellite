# eurosat_ms_band_heavy_raw.csv  (noise: band, 100 images, 1 seeds)

## Mean PSNR by noise level

| method                      |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|------:|
| Band-FFDNet                 |  29.3  |  25.68 |  23.63 | 26.2  |
| Band-BM3D                   |  28.75 |  25.13 |  23.1  | 25.66 |
| BM4D-whitened               |  28.21 |  25    |  23.04 | 25.42 |
| Proposed-MS                 |  28.14 |  24.97 |  23.09 | 25.4  |
| Proposed-MS-DS              |  28.14 |  24.97 |  23.09 | 25.4  |
| Proposed-MS-noCS            |  27.38 |  24.08 |  22.13 | 24.53 |
| Band-NLM                    |  27.02 |  23.54 |  21.77 | 24.11 |
| Band-Tree-sure-bayes        |  26.84 |  23.15 |  21.12 | 23.7  |
| Band-OldPaper-WPTfull-Bayes |  26.81 |  23.11 |  21.06 | 23.66 |
| PCA-DWT-ChenQian            |  26.38 |  23.18 |  21.28 | 23.61 |
| PCA-noWhiten-Tree           |  26.45 |  23.11 |  21.1  | 23.55 |
| Band-DnCNN-blind            |  29.28 |  22.37 |  17.92 | 23.19 |
| Noisy                       |  20.11 |  14.83 |  12.18 | 15.71 |

## Mean SSIM by noise level

| method                      |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|------:|
| Band-FFDNet                 |  0.893 |  0.795 |  0.715 | 0.801 |
| Band-BM3D                   |  0.878 |  0.772 |  0.687 | 0.779 |
| BM4D-whitened               |  0.847 |  0.748 |  0.668 | 0.754 |
| Proposed-MS                 |  0.838 |  0.744 |  0.676 | 0.753 |
| Proposed-MS-DS              |  0.838 |  0.744 |  0.676 | 0.753 |
| Proposed-MS-noCS            |  0.81  |  0.695 |  0.612 | 0.705 |
| Band-DnCNN-blind            |  0.889 |  0.715 |  0.488 | 0.697 |
| Band-Tree-sure-bayes        |  0.815 |  0.682 |  0.585 | 0.694 |
| Band-OldPaper-WPTfull-Bayes |  0.813 |  0.676 |  0.577 | 0.688 |
| PCA-DWT-ChenQian            |  0.795 |  0.675 |  0.588 | 0.686 |
| Band-NLM                    |  0.812 |  0.662 |  0.561 | 0.679 |
| PCA-noWhiten-Tree           |  0.79  |  0.658 |  0.558 | 0.669 |
| Noisy                       |  0.511 |  0.294 |  0.193 | 0.333 |

## Mean SAM by noise level

| method                      |   25.0 |   50.0 |   75.0 |    avg |
|:----------------------------|-------:|-------:|-------:|-------:|
| Band-FFDNet                 |  4.553 |  6.754 |  8.377 |  6.561 |
| Band-BM3D                   |  4.873 |  7.159 |  8.835 |  6.956 |
| Proposed-MS                 |  5.141 |  7.314 |  9.024 |  7.159 |
| Proposed-MS-DS              |  5.142 |  7.315 |  9.023 |  7.16  |
| BM4D-whitened               |  5.228 |  7.47  |  9.302 |  7.333 |
| Band-NLM                    |  5.664 |  8.077 |  9.703 |  7.815 |
| Proposed-MS-noCS            |  5.627 |  8.118 | 10.072 |  7.939 |
| PCA-DWT-ChenQian            |  6.158 |  8.628 | 10.531 |  8.439 |
| PCA-noWhiten-Tree           |  6.178 |  8.833 | 10.955 |  8.655 |
| Band-Tree-sure-bayes        |  6.02  |  8.938 | 11.056 |  8.671 |
| Band-OldPaper-WPTfull-Bayes |  6.042 |  8.993 | 11.163 |  8.733 |
| Band-DnCNN-blind            |  4.635 |  9.709 | 16.107 | 10.151 |
| Noisy                       | 13.205 | 22.683 | 29.131 | 21.673 |

## Proposed-MS-DS vs others (PSNR difference, 95% bootstrap CI, d_z, Holm p)

|   level | vs                          |   mean_diff |   ci_lo |   ci_hi |     d_z |   p_holm |
|--------:|:----------------------------|------------:|--------:|--------:|--------:|---------:|
|      25 | BM4D-whitened               |     -0.0719 | -0.1582 |  0.0113 | -0.1652 |   0.1016 |
|      25 | Band-BM3D                   |     -0.6088 | -0.6905 | -0.5235 | -1.4119 |   0      |
|      25 | Band-DnCNN-blind            |     -1.1387 | -1.2255 | -1.0516 | -2.5454 |   0      |
|      25 | Band-FFDNet                 |     -1.159  | -1.2549 | -1.0653 | -2.3834 |   0      |
|      25 | Band-NLM                    |      1.1165 |  1.0088 |  1.2263 |  1.9933 |   0      |
|      25 | Band-OldPaper-WPTfull-Bayes |      1.33   |  1.1981 |  1.4617 |  1.9812 |   0      |
|      25 | Band-Tree-sure-bayes        |      1.2964 |  1.1629 |  1.4302 |  1.9159 |   0      |
|      25 | PCA-DWT-ChenQian            |      1.7571 |  1.6989 |  1.8121 |  5.966  |   0      |
|      25 | PCA-noWhiten-Tree           |      1.6868 |  1.6289 |  1.7399 |  5.8315 |   0      |
|      25 | Proposed-MS                 |     -0.0026 | -0.0038 | -0.0016 | -0.4609 |   0      |
|      25 | Proposed-MS-noCS            |      0.7559 |  0.7362 |  0.7755 |  7.5147 |   0      |
|      50 | BM4D-whitened               |     -0.0285 | -0.1134 |  0.0546 | -0.0657 |   0.513  |
|      50 | Band-BM3D                   |     -0.156  | -0.2565 | -0.0566 | -0.3066 |   0.0084 |
|      50 | Band-DnCNN-blind            |      2.5993 |  2.4658 |  2.7222 |  3.9813 |   0      |
|      50 | Band-FFDNet                 |     -0.7114 | -0.8349 | -0.5905 | -1.1411 |   0      |
|      50 | Band-NLM                    |      1.4266 |  1.2946 |  1.5571 |  2.1393 |   0      |
|      50 | Band-OldPaper-WPTfull-Bayes |      1.8618 |  1.7396 |  1.9814 |  2.9922 |   0      |
|      50 | Band-Tree-sure-bayes        |      1.8245 |  1.7009 |  1.9461 |  2.897  |   0      |
|      50 | PCA-DWT-ChenQian            |      1.7934 |  1.7219 |  1.8606 |  4.9926 |   0      |
|      50 | PCA-noWhiten-Tree           |      1.8563 |  1.7816 |  1.9251 |  5.0401 |   0      |
|      50 | Proposed-MS                 |     -0.0009 | -0.0016 | -0.0003 | -0.2571 |   0.0232 |
|      50 | Proposed-MS-noCS            |      0.8867 |  0.8651 |  0.9082 |  8.0636 |   0      |
|      75 | BM4D-whitened               |      0.0485 | -0.0393 |  0.1343 |  0.1089 |   0.5573 |
|      75 | Band-BM3D                   |     -0.0079 | -0.1292 |  0.1101 | -0.013  |   0.8966 |
|      75 | Band-DnCNN-blind            |      5.1718 |  5.0208 |  5.3069 |  7.1119 |   0      |
|      75 | Band-FFDNet                 |     -0.5347 | -0.6776 | -0.395  | -0.736  |   0      |
|      75 | Band-NLM                    |      1.3255 |  1.1946 |  1.4575 |  1.9583 |   0      |
|      75 | Band-OldPaper-WPTfull-Bayes |      2.0324 |  1.9238 |  2.138  |  3.6776 |   0      |
|      75 | Band-Tree-sure-bayes        |      1.9737 |  1.8651 |  2.0809 |  3.5469 |   0      |
|      75 | PCA-DWT-ChenQian            |      1.8064 |  1.7265 |  1.8827 |  4.4106 |   0      |
|      75 | PCA-noWhiten-Tree           |      1.9949 |  1.9113 |  2.072  |  4.7651 |   0      |
|      75 | Proposed-MS                 |      0.0001 |  0      |  0.0003 |  0.1714 |   0.2692 |
|      75 | Proposed-MS-noCS            |      0.9581 |  0.9324 |  0.9832 |  7.3249 |   0      |

## Mean runtime (ms / image; contended if run in parallel)

| method                      |   time_s |
|:----------------------------|---------:|
| Noisy                       |     0    |
| PCA-DWT-ChenQian            |    92.14 |
| Proposed-MS-noCS            |   293.47 |
| PCA-noWhiten-Tree           |   336.84 |
| Band-Tree-sure-bayes        |   341.93 |
| Band-OldPaper-WPTfull-Bayes |   404.32 |
| Band-NLM                    |   569.58 |
| Band-FFDNet                 |   780.67 |
| Band-DnCNN-blind            |  2903.24 |
| Proposed-MS-DS              |  4562.26 |
| Proposed-MS                 |  4622.01 |
| BM4D-whitened               | 27536    |
| Band-BM3D                   | 30474.7  |

## Noise-estimate check (level vs mean MAD estimate)

|   level |   sigma_hat |
|--------:|------------:|
|      25 |       25.83 |
|      50 |       50.44 |
|      75 |       75.36 |
