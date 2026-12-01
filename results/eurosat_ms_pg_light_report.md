# eurosat_ms_pg_light_raw.csv  (noise: pg, 400 images, 2 seeds)

## Mean PSNR by noise level

| method                      |   1.0:5.0 |   10.0:20.0 |   4.0:10.0 |   avg |
|:----------------------------|----------:|------------:|-----------:|------:|
| Proposed-MS                 |     31.43 |       25.85 |      28.19 | 28.49 |
| PCA-noWhiten-Tree           |     30.88 |       25.09 |      27.5  | 27.82 |
| Proposed-MS-noCS            |     30.79 |       25.06 |      27.48 | 27.78 |
| PCA-DWT-ChenQian            |     30.74 |       25.1  |      27.41 | 27.75 |
| Band-NLM                    |     30.79 |       24.32 |      26.99 | 27.37 |
| Band-Tree-sure-bayes        |     30.78 |       24.1  |      26.87 | 27.25 |
| Band-OldPaper-WPTfull-Bayes |     30.68 |       24.09 |      26.84 | 27.2  |
| Noisy                       |     27.18 |       17.11 |      21.3  | 21.86 |

## Mean SSIM by noise level

| method                      |   1.0:5.0 |   10.0:20.0 |   4.0:10.0 |   avg |
|:----------------------------|----------:|------------:|-----------:|------:|
| Proposed-MS                 |     0.922 |       0.792 |      0.859 | 0.858 |
| PCA-DWT-ChenQian            |     0.908 |       0.765 |      0.837 | 0.837 |
| PCA-noWhiten-Tree           |     0.91  |       0.754 |      0.835 | 0.833 |
| Proposed-MS-noCS            |     0.91  |       0.75  |      0.834 | 0.831 |
| Band-Tree-sure-bayes        |     0.917 |       0.731 |      0.831 | 0.826 |
| Band-OldPaper-WPTfull-Bayes |     0.915 |       0.728 |      0.829 | 0.824 |
| Band-NLM                    |     0.915 |       0.719 |      0.827 | 0.82  |
| Noisy                       |     0.78  |       0.359 |      0.551 | 0.563 |

## Mean SAM by noise level

| method                      |   1.0:5.0 |   10.0:20.0 |   4.0:10.0 |    avg |
|:----------------------------|----------:|------------:|-----------:|-------:|
| Proposed-MS                 |     3.336 |       6.167 |      4.734 |  4.746 |
| PCA-DWT-ChenQian            |     3.593 |       6.651 |      5.142 |  5.129 |
| PCA-noWhiten-Tree           |     3.548 |       6.75  |      5.132 |  5.143 |
| Proposed-MS-noCS            |     3.589 |       6.781 |      5.144 |  5.171 |
| Band-NLM                    |     3.535 |       6.956 |      5.218 |  5.237 |
| Band-Tree-sure-bayes        |     3.591 |       7.582 |      5.539 |  5.571 |
| Band-OldPaper-WPTfull-Bayes |     3.623 |       7.6   |      5.554 |  5.593 |
| Noisy                       |     5.546 |      17.404 |     10.819 | 11.256 |

## Proposed-MS vs others (PSNR difference, 95% bootstrap CI, d_z, Holm p)

| level     | vs                          |   mean_diff |   ci_lo |   ci_hi |    d_z |   p_holm |
|:----------|:----------------------------|------------:|--------:|--------:|-------:|---------:|
| 1.0:5.0   | Band-NLM                    |      0.634  |  0.5729 |  0.6942 | 1.0247 |        0 |
| 1.0:5.0   | Band-OldPaper-WPTfull-Bayes |      0.7479 |  0.693  |  0.8018 | 1.3493 |        0 |
| 1.0:5.0   | Band-Tree-sure-bayes        |      0.6495 |  0.5939 |  0.7046 | 1.1515 |        0 |
| 1.0:5.0   | PCA-DWT-ChenQian            |      0.6846 |  0.6601 |  0.7084 | 2.7757 |        0 |
| 1.0:5.0   | PCA-noWhiten-Tree           |      0.5501 |  0.5268 |  0.5719 | 2.3995 |        0 |
| 1.0:5.0   | Proposed-MS-noCS            |      0.6332 |  0.6242 |  0.6415 | 7.2908 |        0 |
| 10.0:20.0 | Band-NLM                    |      1.5386 |  1.4673 |  1.6078 | 2.1145 |        0 |
| 10.0:20.0 | Band-OldPaper-WPTfull-Bayes |      1.7645 |  1.7117 |  1.8167 | 3.3083 |        0 |
| 10.0:20.0 | Band-Tree-sure-bayes        |      1.7508 |  1.6978 |  1.8031 | 3.2724 |        0 |
| 10.0:20.0 | PCA-DWT-ChenQian            |      0.755  |  0.7439 |  0.7658 | 6.7623 |        0 |
| 10.0:20.0 | PCA-noWhiten-Tree           |      0.7672 |  0.7563 |  0.7783 | 6.8621 |        0 |
| 10.0:20.0 | Proposed-MS-noCS            |      0.7933 |  0.7827 |  0.8042 | 7.2099 |        0 |
| 4.0:10.0  | Band-NLM                    |      1.1978 |  1.1397 |  1.2545 | 2.0052 |        0 |
| 4.0:10.0  | Band-OldPaper-WPTfull-Bayes |      1.3442 |  1.2902 |  1.3983 | 2.4388 |        0 |
| 4.0:10.0  | Band-Tree-sure-bayes        |      1.3138 |  1.2594 |  1.3681 | 2.3625 |        0 |
| 4.0:10.0  | PCA-DWT-ChenQian            |      0.7749 |  0.76   |  0.7893 | 5.1567 |        0 |
| 4.0:10.0  | PCA-noWhiten-Tree           |      0.6899 |  0.6761 |  0.7031 | 4.935  |        0 |
| 4.0:10.0  | Proposed-MS-noCS            |      0.705  |  0.6958 |  0.7143 | 7.5311 |        0 |

## Mean runtime (ms / image; contended if run in parallel)

| method                      |   time_s |
|:----------------------------|---------:|
| Noisy                       |     0    |
| PCA-DWT-ChenQian            |    57.47 |
| Band-NLM                    |   198.62 |
| Proposed-MS-noCS            |   229.29 |
| Band-Tree-sure-bayes        |   231.88 |
| PCA-noWhiten-Tree           |   236.58 |
| Band-OldPaper-WPTfull-Bayes |   259.17 |
| Proposed-MS                 |  3588.67 |

## Noise-estimate check (level vs mean MAD estimate)

| level     |   sigma_hat |
|:----------|------------:|
| 1.0:5.0   |        8.43 |
| 10.0:20.0 |       23.81 |
| 4.0:10.0  |       15.77 |
