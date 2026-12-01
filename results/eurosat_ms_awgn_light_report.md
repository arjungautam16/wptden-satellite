# eurosat_ms_awgn_light_raw.csv  (noise: awgn, 400 images, 2 seeds)

## Mean PSNR by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|-------:|------:|
| Proposed-MS                 |  32.05 |  27.82 |  24.74 |  22.91 | 26.88 |
| PCA-DWT-ChenQian            |  31.41 |  27.05 |  24.02 |  22.27 | 26.19 |
| PCA-noWhiten-Tree           |  31.54 |  27.13 |  23.94 |  22.04 | 26.17 |
| Proposed-MS-noCS            |  31.43 |  27.12 |  23.94 |  22.04 | 26.13 |
| Band-NLM                    |  31.52 |  26.56 |  23.17 |  21.48 | 25.68 |
| Band-Tree-sure-bayes        |  31.48 |  26.38 |  22.84 |  20.91 | 25.4  |
| Band-OldPaper-WPTfull-Bayes |  31.37 |  26.35 |  22.83 |  20.87 | 25.35 |
| Noisy                       |  28.3  |  20.56 |  15.03 |  12.13 | 19.01 |

## Mean SSIM by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |   avg |
|:----------------------------|-------:|-------:|-------:|-------:|------:|
| Proposed-MS                 |  0.927 |  0.843 |  0.746 |  0.672 | 0.797 |
| PCA-DWT-ChenQian            |  0.914 |  0.818 |  0.714 |  0.638 | 0.771 |
| PCA-noWhiten-Tree           |  0.916 |  0.815 |  0.695 |  0.605 | 0.758 |
| Proposed-MS-noCS            |  0.916 |  0.814 |  0.695 |  0.605 | 0.757 |
| Band-Tree-sure-bayes        |  0.922 |  0.805 |  0.667 |  0.571 | 0.741 |
| Band-OldPaper-WPTfull-Bayes |  0.92  |  0.803 |  0.662 |  0.563 | 0.737 |
| Band-NLM                    |  0.922 |  0.803 |  0.652 |  0.552 | 0.732 |
| Noisy                       |  0.796 |  0.494 |  0.261 |  0.161 | 0.428 |

## Mean SAM by noise level

| method                      |   10.0 |   25.0 |   50.0 |   75.0 |    avg |
|:----------------------------|-------:|-------:|-------:|-------:|-------:|
| Proposed-MS                 |  3.316 |  5.225 |  7.308 |  8.97  |  6.205 |
| PCA-DWT-ChenQian            |  3.558 |  5.665 |  7.853 |  9.545 |  6.655 |
| Band-NLM                    |  3.51  |  5.787 |  8.152 |  9.726 |  6.794 |
| PCA-noWhiten-Tree           |  3.515 |  5.675 |  8.054 |  9.968 |  6.803 |
| Proposed-MS-noCS            |  3.562 |  5.683 |  8.055 |  9.968 |  6.817 |
| Band-Tree-sure-bayes        |  3.579 |  6.241 |  9.076 | 11.079 |  7.494 |
| Band-OldPaper-WPTfull-Bayes |  3.613 |  6.254 |  9.109 | 11.17  |  7.537 |
| Noisy                       |  5.382 | 12.613 | 22.244 | 29.135 | 17.344 |

## Proposed-MS vs others (PSNR difference, 95% bootstrap CI, d_z, Holm p)

|   level | vs                          |   mean_diff |   ci_lo |   ci_hi |    d_z |   p_holm |
|--------:|:----------------------------|------------:|--------:|--------:|-------:|---------:|
|      10 | Band-NLM                    |      0.5319 |  0.4655 |  0.5972 | 0.7892 |        0 |
|      10 | Band-OldPaper-WPTfull-Bayes |      0.6854 |  0.6292 |  0.74   | 1.2279 |        0 |
|      10 | Band-Tree-sure-bayes        |      0.5674 |  0.5109 |  0.6225 | 1.0049 |        0 |
|      10 | PCA-DWT-ChenQian            |      0.638  |  0.6113 |  0.6639 | 2.3847 |        0 |
|      10 | PCA-noWhiten-Tree           |      0.5066 |  0.4805 |  0.5314 | 1.958  |        0 |
|      10 | Proposed-MS-noCS            |      0.6162 |  0.6077 |  0.6243 | 7.3236 |        0 |
|      25 | Band-NLM                    |      1.2606 |  1.1969 |  1.3229 | 1.9315 |        0 |
|      25 | Band-OldPaper-WPTfull-Bayes |      1.4661 |  1.4107 |  1.5207 | 2.6412 |        0 |
|      25 | Band-Tree-sure-bayes        |      1.4407 |  1.3844 |  1.4959 | 2.5739 |        0 |
|      25 | PCA-DWT-ChenQian            |      0.7645 |  0.7505 |  0.778  | 5.4679 |        0 |
|      25 | PCA-noWhiten-Tree           |      0.6894 |  0.6761 |  0.7022 | 5.1027 |        0 |
|      25 | Proposed-MS-noCS            |      0.7009 |  0.6914 |  0.7103 | 7.3181 |        0 |
|      50 | Band-NLM                    |      1.5748 |  1.4983 |  1.6497 | 2.0514 |        0 |
|      50 | Band-OldPaper-WPTfull-Bayes |      1.9184 |  1.8667 |  1.9689 | 3.7052 |        0 |
|      50 | Band-Tree-sure-bayes        |      1.9037 |  1.852  |  1.9544 | 3.6717 |        0 |
|      50 | PCA-DWT-ChenQian            |      0.7255 |  0.7149 |  0.736  | 6.7124 |        0 |
|      50 | PCA-noWhiten-Tree           |      0.8023 |  0.7905 |  0.8142 | 6.7475 |        0 |
|      50 | Proposed-MS-noCS            |      0.8009 |  0.7899 |  0.812  | 7.2634 |        0 |
|      75 | Band-NLM                    |      1.4345 |  1.3574 |  1.5077 | 1.8821 |        0 |
|      75 | Band-OldPaper-WPTfull-Bayes |      2.0423 |  1.9942 |  2.0897 | 4.3076 |        0 |
|      75 | Band-Tree-sure-bayes        |      2.0044 |  1.9565 |  2.0513 | 4.2353 |        0 |
|      75 | PCA-DWT-ChenQian            |      0.641  |  0.6313 |  0.651  | 6.3808 |        0 |
|      75 | PCA-noWhiten-Tree           |      0.8686 |  0.8561 |  0.8814 | 6.7796 |        0 |
|      75 | Proposed-MS-noCS            |      0.8711 |  0.8593 |  0.8828 | 7.3348 |        0 |

## Mean runtime (ms / image; contended if run in parallel)

| method                      |   time_s |
|:----------------------------|---------:|
| Noisy                       |     0    |
| PCA-DWT-ChenQian            |    41.63 |
| Band-NLM                    |   159.27 |
| Proposed-MS-noCS            |   173.19 |
| Band-Tree-sure-bayes        |   176.12 |
| PCA-noWhiten-Tree           |   180.41 |
| Band-OldPaper-WPTfull-Bayes |   199.14 |
| Proposed-MS                 |  2761.78 |

## Noise-estimate check (level vs mean MAD estimate)

|   level |   sigma_hat |
|--------:|------------:|
|      10 |       11.21 |
|      25 |       25.69 |
|      50 |       50.36 |
|      75 |       75.3  |
