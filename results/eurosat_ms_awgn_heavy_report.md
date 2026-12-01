# eurosat_ms_awgn_heavy_raw.csv  (noise: awgn, 100 images, 1 seeds)

## Mean PSNR by noise level

| method                      |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|------:|
| Band-FFDNet                 |  28.72 |  25.26 |  23.37 | 25.78 |
| BM4D-whitened               |  28.17 |  25    |  23.09 | 25.42 |
| Band-BM3D                   |  28.13 |  24.71 |  22.84 | 25.22 |
| Proposed-MS                 |  27.85 |  24.76 |  22.93 | 25.18 |
| Proposed-MS-DS              |  27.85 |  24.76 |  22.93 | 25.18 |
| PCA-DWT-ChenQian            |  27.08 |  24.03 |  22.29 | 24.46 |
| PCA-noWhiten-Tree           |  27.15 |  23.95 |  22.06 | 24.39 |
| Proposed-MS-noCS            |  27.14 |  23.95 |  22.05 | 24.38 |
| Band-DnCNN-blind            |  28.69 |  25.15 |  19.05 | 24.3  |
| Band-NLM                    |  26.57 |  23.18 |  21.51 | 23.75 |
| Band-Tree-sure-bayes        |  26.39 |  22.83 |  20.91 | 23.38 |
| Band-OldPaper-WPTfull-Bayes |  26.37 |  22.82 |  20.88 | 23.35 |
| Noisy                       |  20.56 |  15.04 |  12.14 | 15.91 |

## Mean SSIM by noise level

| method                      |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|------:|
| Band-FFDNet                 |  0.883 |  0.779 |  0.701 | 0.788 |
| Band-BM3D                   |  0.865 |  0.754 |  0.672 | 0.764 |
| BM4D-whitened               |  0.852 |  0.751 |  0.671 | 0.758 |
| Proposed-MS                 |  0.841 |  0.743 |  0.669 | 0.751 |
| Proposed-MS-DS              |  0.841 |  0.743 |  0.669 | 0.751 |
| PCA-DWT-ChenQian            |  0.816 |  0.709 |  0.635 | 0.72  |
| PCA-noWhiten-Tree           |  0.812 |  0.691 |  0.602 | 0.702 |
| Proposed-MS-noCS            |  0.812 |  0.691 |  0.602 | 0.702 |
| Band-DnCNN-blind            |  0.879 |  0.771 |  0.42  | 0.69  |
| Band-Tree-sure-bayes        |  0.803 |  0.662 |  0.567 | 0.678 |
| Band-OldPaper-WPTfull-Bayes |  0.801 |  0.658 |  0.559 | 0.673 |
| Band-NLM                    |  0.8   |  0.646 |  0.547 | 0.664 |
| Noisy                       |  0.491 |  0.258 |  0.16  | 0.303 |

## Mean SAM by noise level

| method                      |   25.0 |   50.0 |   75.0 |    avg |
|:----------------------------|-------:|-------:|-------:|-------:|
| Band-FFDNet                 |  4.816 |  7.005 |  8.519 |  6.78  |
| Band-BM3D                   |  5.163 |  7.388 |  8.97  |  7.174 |
| Proposed-MS                 |  5.262 |  7.382 |  9.056 |  7.233 |
| Proposed-MS-DS              |  5.263 |  7.382 |  9.056 |  7.234 |
| BM4D-whitened               |  5.197 |  7.376 |  9.178 |  7.25  |
| PCA-DWT-ChenQian            |  5.711 |  7.941 |  9.641 |  7.764 |
| Band-NLM                    |  5.855 |  8.238 |  9.803 |  7.965 |
| PCA-noWhiten-Tree           |  5.727 |  8.146 | 10.067 |  7.98  |
| Proposed-MS-noCS            |  5.728 |  8.145 | 10.077 |  7.983 |
| Band-DnCNN-blind            |  4.904 |  7.155 | 14.433 |  8.831 |
| Band-Tree-sure-bayes        |  6.31  |  9.196 | 11.211 |  8.906 |
| Band-OldPaper-WPTfull-Bayes |  6.322 |  9.23  | 11.302 |  8.951 |
| Noisy                       | 12.74  | 22.399 | 29.3   | 21.48  |

## Proposed-MS-DS vs others (PSNR difference, 95% bootstrap CI, d_z, Holm p)

|   level | vs                          |   mean_diff |   ci_lo |   ci_hi |     d_z |   p_holm |
|--------:|:----------------------------|------------:|--------:|--------:|--------:|---------:|
|      25 | BM4D-whitened               |     -0.3181 | -0.4237 | -0.2149 | -0.599  |   0      |
|      25 | Band-BM3D                   |     -0.2774 | -0.3814 | -0.174  | -0.5203 |   0      |
|      25 | Band-DnCNN-blind            |     -0.8411 | -0.938  | -0.7438 | -1.6952 |   0      |
|      25 | Band-FFDNet                 |     -0.8678 | -0.9786 | -0.761  | -1.5567 |   0      |
|      25 | Band-NLM                    |      1.277  |  1.1504 |  1.4011 |  1.9812 |   0      |
|      25 | Band-OldPaper-WPTfull-Bayes |      1.4803 |  1.3683 |  1.5901 |  2.6157 |   0      |
|      25 | Band-Tree-sure-bayes        |      1.456  |  1.3427 |  1.567  |  2.5346 |   0      |
|      25 | PCA-DWT-ChenQian            |      0.7712 |  0.748  |  0.7938 |  6.7365 |   0      |
|      25 | PCA-noWhiten-Tree           |      0.6989 |  0.6755 |  0.7208 |  6.0119 |   0      |
|      25 | Proposed-MS                 |     -0.0016 | -0.0026 | -0.0008 | -0.3382 |   0.001  |
|      25 | Proposed-MS-noCS            |      0.7043 |  0.6871 |  0.721  |  8.1165 |   0      |
|      50 | BM4D-whitened               |     -0.2408 | -0.3373 | -0.1467 | -0.4929 |   0      |
|      50 | Band-BM3D                   |      0.0554 | -0.0705 |  0.1795 |  0.0868 |   0.7754 |
|      50 | Band-DnCNN-blind            |     -0.3899 | -0.5129 | -0.2685 | -0.6215 |   0      |
|      50 | Band-FFDNet                 |     -0.4956 | -0.6307 | -0.3613 | -0.7172 |   0      |
|      50 | Band-NLM                    |      1.5814 |  1.4329 |  1.7296 |  2.0828 |   0      |
|      50 | Band-OldPaper-WPTfull-Bayes |      1.9447 |  1.8361 |  2.0469 |  3.5785 |   0      |
|      50 | Band-Tree-sure-bayes        |      1.9296 |  1.8198 |  2.0337 |  3.4932 |   0      |
|      50 | PCA-DWT-ChenQian            |      0.7343 |  0.7129 |  0.7563 |  6.7353 |   0      |
|      50 | PCA-noWhiten-Tree           |      0.8098 |  0.7832 |  0.8365 |  5.8624 |   0      |
|      50 | Proposed-MS                 |     -0.0002 | -0.0005 |  0.0002 | -0.0853 |   0.7754 |
|      50 | Proposed-MS-noCS            |      0.8084 |  0.7873 |  0.8295 |  7.5386 |   0      |
|      75 | BM4D-whitened               |     -0.1616 | -0.2452 | -0.0818 | -0.3887 |   0.0006 |
|      75 | Band-BM3D                   |      0.0926 | -0.0389 |  0.2203 |  0.1396 |   0.3318 |
|      75 | Band-DnCNN-blind            |      3.8824 |  3.7542 |  4.0059 |  6.1195 |   0      |
|      75 | Band-FFDNet                 |     -0.4367 | -0.5862 | -0.2898 | -0.5755 |   0      |
|      75 | Band-NLM                    |      1.418  |  1.2767 |  1.5574 |  1.9723 |   0      |
|      75 | Band-OldPaper-WPTfull-Bayes |      2.0524 |  1.9501 |  2.1511 |  3.9659 |   0      |
|      75 | Band-Tree-sure-bayes        |      2.0169 |  1.9154 |  2.1143 |  3.9082 |   0      |
|      75 | PCA-DWT-ChenQian            |      0.642  |  0.6184 |  0.666  |  5.2705 |   0      |
|      75 | PCA-noWhiten-Tree           |      0.8712 |  0.8411 |  0.9011 |  5.6918 |   0      |
|      75 | Proposed-MS                 |     -0.0002 | -0.0006 |  0.0002 | -0.1003 |   0.3318 |
|      75 | Proposed-MS-noCS            |      0.8765 |  0.8538 |  0.8994 |  7.6126 |   0      |

## Mean runtime (ms / image; contended if run in parallel)

| method                      |   time_s |
|:----------------------------|---------:|
| Noisy                       |     0    |
| PCA-DWT-ChenQian            |    95.58 |
| Proposed-MS-noCS            |   255.57 |
| PCA-noWhiten-Tree           |   358.89 |
| Band-Tree-sure-bayes        |   370    |
| Band-OldPaper-WPTfull-Bayes |   427.51 |
| Band-NLM                    |   570.17 |
| Band-FFDNet                 |   842.1  |
| Band-DnCNN-blind            |  2887.57 |
| Proposed-MS                 |  3740.9  |
| Proposed-MS-DS              |  4235.25 |
| BM4D-whitened               | 29444.9  |
| Band-BM3D                   | 33796    |

## Noise-estimate check (level vs mean MAD estimate)

|   level |   sigma_hat |
|--------:|------------:|
|      25 |       25.65 |
|      50 |       50.32 |
|      75 |       75.18 |
