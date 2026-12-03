# First check: sentiment against forward returns

Run by `psm check` exactly as written in [PREREGISTRATION.md](../PREREGISTRATION.md). 143 whole hours, 27 Nov 19:00 to 3 Dec 18:00 UTC. Sample is the first 96 hours, holdout the rest. rho is Spearman. p is a circular-shift permutation test (2,000 shifts). Rule: long above +50, short below -50, flat otherwise, round-trip cost 0.11%.

## SOL

| Signal | Horizon | Sample n | rho | p | Hit rate | Holdout n | rho | p | Hit rate | Rule net % (sample / holdout, active hours) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A, talk (bull share of X posts) | 1h | 96 | 0.094 | 0.311 | 0.48 | 46 | -0.078 | 0.623 | 0.43 | +0.02 (30) / -0.35 (8) |
| A, talk (bull share of X posts) | 4h | 96 | 0.251 | 0.070 | 0.61 | 43 | 0.123 | 0.436 | 0.42 | +0.39 (30) / -0.51 (8) |
| A, talk (bull share of X posts) | 24h | 96 | 0.162 | 0.188 | 0.48 | 23 | 0.179 | 0.528 | 0.09 | +0.30 (30) / -3.71 (4) |
| B, positioning (funding percentile) | 1h | 96 | -0.020 | 0.855 | 0.46 | 46 | 0.192 | 0.119 | 0.48 | -0.12 (60) / +0.21 (40) |
| B, positioning (funding percentile) | 4h | 96 | 0.044 | 0.750 | 0.55 | 43 | 0.209 | 0.412 | 0.47 | -0.10 (60) / +0.56 (37) |
| B, positioning (funding percentile) | 24h | 96 | -0.143 | 0.629 | 0.40 | 23 | -0.151 | 0.868 | 0.61 | -0.40 (60) / -0.82 (18) |
| C, blend of A and B | 1h | 96 | 0.055 | 0.533 | 0.47 | 46 | 0.086 | 0.490 | 0.46 | -0.12 (15) / +0.19 (11) |
| C, blend of A and B | 4h | 96 | 0.258 | 0.170 | 0.60 | 43 | 0.140 | 0.631 | 0.44 | -0.12 (15) / +1.73 (11) |
| C, blend of A and B | 24h | 96 | -0.035 | 0.859 | 0.39 | 23 | -0.100 | 0.926 | 0.52 | +0.60 (15) / -1.52 (2) |

Does the talk follow price? Spearman between the signal and the log return over the 4 hours ending at the signal hour:

| Signal | n | rho | p |
| --- | ---: | ---: | ---: |
| A, talk (bull share of X posts) | 139 | -0.079 | 0.524 |
| B, positioning (funding percentile) | 139 | +0.439 | 0.010 |

## HYPE

| Signal | Horizon | Sample n | rho | p | Hit rate | Holdout n | rho | p | Hit rate | Rule net % (sample / holdout, active hours) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A, talk (bull share of X posts) | 1h | 96 | 0.070 | 0.506 | 0.53 | 46 | 0.167 | 0.114 | 0.54 | +0.18 (30) / +0.32 (10) |
| A, talk (bull share of X posts) | 4h | 96 | 0.052 | 0.876 | 0.46 | 43 | 0.050 | 0.750 | 0.49 | +0.33 (30) / +0.59 (10) |
| A, talk (bull share of X posts) | 24h | 96 | -0.257 | 0.189 | 0.42 | 23 | -0.058 | 0.702 | 0.56 | -0.74 (30) / +3.04 (4) |
| B, positioning (funding percentile) | 1h | 96 | -0.020 | 0.837 | 0.53 | 46 | 0.024 | 0.902 | 0.43 | -0.18 (29) / +0.34 (12) |
| B, positioning (funding percentile) | 4h | 96 | -0.024 | 0.897 | 0.50 | 43 | 0.450 | 0.060 | 0.42 | -0.31 (29) / +3.90 (9) |
| B, positioning (funding percentile) | 24h | 96 | -0.206 | 0.420 | 0.46 | 23 | 0.489 | 0.032 | 0.09 | -2.61 (29) / +13.57 (2) |
| C, blend of A and B | 1h | 96 | 0.037 | 0.761 | 0.49 | 46 | 0.115 | 0.370 | 0.54 | -0.07 (12) / +0.75 (4) |
| C, blend of A and B | 4h | 96 | 0.008 | 0.980 | 0.46 | 43 | 0.285 | 0.123 | 0.63 | +0.20 (12) / +3.85 (3) |
| C, blend of A and B | 24h | 96 | -0.351 | 0.206 | 0.38 | 23 | 0.294 | 0.070 | 0.48 | -0.88 (12) / none |

Does the talk follow price? Spearman between the signal and the log return over the 4 hours ending at the signal hour:

| Signal | n | rho | p |
| --- | ---: | ---: | ---: |
| A, talk (bull share of X posts) | 139 | +0.295 | 0.031 |
| B, positioning (funding percentile) | 139 | -0.000 | 1.000 |

## Verdict

0 of 18 coin, signal and horizon combinations met the preregistered bar (same sign in sample and holdout, both p below 0.05, rule positive after cost in both). 
**No relationship found** between these sentiment signals and forward returns at 1h, 4h or 24h.
1 of 36 sample and holdout cells have a permutation p-value under 0.05 on their own: HYPE B 24h holdout. With 36 cells, about 2 would be expected by chance.

Backward-looking: SOL signal B against the past 4h return, rho +0.44, p 0.010; HYPE signal A against the past 4h return, rho +0.29, p 0.031. That is the shape a lagging signal has (it follows price), but it was not part of the pass bar and 4 such comparisons were made.

What this does not say: it does not show sentiment is useless. Six days, one sell-off, hourly overlapping returns and crude word counts are a weak test. The live meter has more inputs than this check could grade and stays labelled untested.
