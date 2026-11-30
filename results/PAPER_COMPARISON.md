# Paper comparison

Means and sample SD across five reports. A fit is reused within each standalone run. Repeated training fields describe one fit. The source values are printed means from [Tables 1–3](https://doi.org/10.14778/3659437.3659441). Differences are observed minus published. REPRODUCED marks agreement at the displayed decimal precision; PARTIALLY REPRODUCED marks an executed comparable row whose value differs. This is a descriptive rule. The published 4k latency is approximate. The upstream training-table sums overlap.

|   table | dataset   | model   | metric                |     paper |      mean |      sd |   difference |   relative_pct | status               |
|--------:|:----------|:--------|:----------------------|----------:|----------:|--------:|-------------:|---------------:|:---------------------|
|       1 | Fraud     | LGBM    | ML inference ms       |   50.0000 |   54.1862 | 79.0259 |       4.1862 |         8.3725 | PARTIALLY REPRODUCED |
|       1 | Fraud     | LGBM    | InferDB inference ms  |    0.0200 |    0.0232 |  0.0012 |       0.0032 |        16.2291 | REPRODUCED           |
|       1 | Fraud     | LGBM    | preprocessing s       |    0.3000 |    0.9686 |  0.0000 |       0.6686 |       222.8736 | PARTIALLY REPRODUCED |
|       1 | Fraud     | LGBM    | learning field s      |    7.0000 |    4.0944 |  0.0000 |      -2.9056 |       -41.5091 | PARTIALLY REPRODUCED |
|       1 | Fraud     | LGBM    | ML table total s      |    7.0000 |    5.0630 |  0.0000 |      -1.9370 |       -27.6716 | PARTIALLY REPRODUCED |
|       1 | Fraud     | LGBM    | embedding transform s |    0.6000 |    0.4502 |  0.0078 |      -0.1498 |       -24.9683 | PARTIALLY REPRODUCED |
|       1 | Fraud     | LGBM    | selection s           |    4.3000 |    4.5393 |  0.0150 |       0.2393 |         5.5657 | PARTIALLY REPRODUCED |
|       1 | Fraud     | LGBM    | population field s    |   17.0000 |   13.2047 |  0.1519 |      -3.7953 |       -22.3255 | PARTIALLY REPRODUCED |
|       1 | Fraud     | LGBM    | index table total s   |   22.0000 |   18.1942 |  0.1620 |      -3.8058 |       -17.2992 | PARTIALLY REPRODUCED |
|       2 | Fraud     | LGBM    | model macro f1        |    0.9400 |    0.9386 |  0.0000 |      -0.0014 |        -0.1527 | REPRODUCED           |
|       2 | Fraud     | LGBM    | model macro recall    |    0.9300 |    0.9337 |  0.0000 |       0.0037 |         0.4017 | REPRODUCED           |
|       2 | Fraud     | LGBM    | model macro precision |    0.9400 |    0.9435 |  0.0000 |       0.0035 |         0.3727 | REPRODUCED           |
|       2 | Fraud     | LGBM    | index macro f1        |    0.9000 |    0.8984 |  0.0000 |      -0.0016 |        -0.1819 | REPRODUCED           |
|       2 | Fraud     | LGBM    | index macro recall    |    0.9000 |    0.8969 |  0.0000 |      -0.0031 |        -0.3444 | REPRODUCED           |
|       2 | Fraud     | LGBM    | index macro precision |    0.9000 |    0.8998 |  0.0000 |      -0.0002 |        -0.0182 | REPRODUCED           |
|       2 | Fraud     | XGB     | model macro f1        |    0.9400 |    0.9426 |  0.0000 |       0.0026 |         0.2769 | REPRODUCED           |
|       2 | Fraud     | XGB     | model macro recall    |    0.9100 |    0.9117 |  0.0000 |       0.0017 |         0.1907 | REPRODUCED           |
|       2 | Fraud     | XGB     | model macro precision |    0.9800 |    0.9785 |  0.0000 |      -0.0015 |        -0.1539 | REPRODUCED           |
|       2 | Fraud     | XGB     | index macro f1        |    0.9000 |    0.9043 |  0.0000 |       0.0043 |         0.4733 | REPRODUCED           |
|       2 | Fraud     | XGB     | index macro recall    |    0.9000 |    0.9043 |  0.0000 |       0.0043 |         0.4733 | REPRODUCED           |
|       2 | Fraud     | XGB     | index macro precision |    0.9000 |    0.9043 |  0.0000 |       0.0043 |         0.4733 | REPRODUCED           |
|       2 | Rice      | XGB     | model macro f1        |    0.9900 |    0.9992 |  0.0000 |       0.0092 |         0.9280 | PARTIALLY REPRODUCED |
|       2 | Rice      | XGB     | model macro recall    |    0.9900 |    0.9992 |  0.0000 |       0.0092 |         0.9281 | PARTIALLY REPRODUCED |
|       2 | Rice      | XGB     | model macro precision |    0.9900 |    0.9992 |  0.0000 |       0.0092 |         0.9280 | PARTIALLY REPRODUCED |
|       2 | Rice      | XGB     | index macro f1        |    0.9400 |    0.9354 |  0.0000 |      -0.0046 |        -0.4880 | REPRODUCED           |
|       2 | Rice      | XGB     | index macro recall    |    0.9400 |    0.9355 |  0.0000 |      -0.0045 |        -0.4818 | REPRODUCED           |
|       2 | Rice      | XGB     | index macro precision |    0.9400 |    0.9356 |  0.0000 |      -0.0044 |        -0.4699 | REPRODUCED           |
|       3 | Fraud     | XGB     | pgml encode ms        |   70.0000 |  890.8180 |  3.1057 |     820.8180 |      1172.5971 | PARTIALLY REPRODUCED |
|       3 | Fraud     | XGB     | pgml score ms         | 4000.0000 | 1445.9508 | 11.8727 |   -2554.0492 |       -63.8512 | PARTIALLY REPRODUCED |
|       3 | Fraud     | XGB     | pgml total ms         | 4000.0000 | 2336.7688 | 13.2648 |   -1663.2312 |       -41.5808 | PARTIALLY REPRODUCED |
|       3 | Fraud     | XGB     | pgml size MB          |    0.6100 |    0.6153 |  0.0000 |       0.0053 |         0.8749 | PARTIALLY REPRODUCED |
|       3 | Fraud     | XGB     | inferdb encode ms     |   65.0000 |   58.2906 |  1.1677 |      -6.7094 |       -10.3222 | PARTIALLY REPRODUCED |
|       3 | Fraud     | XGB     | inferdb score ms      |   42.0000 |   11.8178 |  0.7084 |     -30.1822 |       -71.8624 | PARTIALLY REPRODUCED |
|       3 | Fraud     | XGB     | inferdb total ms      |  108.0000 |   70.1084 |  1.0712 |     -37.8916 |       -35.0848 | PARTIALLY REPRODUCED |
|       3 | Fraud     | XGB     | inferdb size MB       |    0.2100 |    0.2130 |  0.0000 |       0.0030 |         1.4248 | REPRODUCED           |

Other model/dataset pairs in Tables 1–3: NOT ATTEMPTED. Native Fraud repeats and the width sweep are separate analyses. Different processors, package versions for the native runs, cold first passes, ten unpaired latency samples, and separate PGML training limit attribution.
