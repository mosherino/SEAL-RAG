# Table 4: SEAL-RAG (fixed) vs Adaptive-k, 2WikiMultiHopQA (N = 200), k = 5

Exact McNemar on paired questions; Holm correction across the two Adaptive-k variants within each model. Evidence metrics recomputed identically for all methods (set precision = hits/|E|; recall = hits/|gold|).

## gpt-4o-mini

| Method | Judge-EM [95% CI] | Set precision | Recall | mean \|E\| | SEAL − method (pp) [95% CI] | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Adaptive-k (Buffer) | 60.5 [53.5, 67.0] | 25.8 | 77.5 | 7.05 | +10.0 [+3.5, +16.5] | 0.0045 | 0.0045 |
| Adaptive-k (No Buffer) | 40.5 [33.5, 47.5] | 86.3 | 61.5 | 2.05 | +30.0 [+22.5, +37.5] | 1.4e-12 | 2.8e-12 |
| **SEAL-RAG (fixed)** | **70.5** [64.0, 76.5] | 94.9 | 85.0 | 2.10 | — | — | — |

## gpt-4o

| Method | Judge-EM [95% CI] | Set precision | Recall | mean \|E\| | SEAL − method (pp) [95% CI] | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Adaptive-k (Buffer) | 66.5 [59.5, 73.0] | 25.8 | 77.5 | 7.05 | +6.5 [+0.5, +13.0] | 0.06 | 0.06 |
| Adaptive-k (No Buffer) | 41.5 [34.5, 48.0] | 86.3 | 61.5 | 2.05 | +31.5 [+23.5, +39.5] | 5.8e-13 | 1.2e-12 |
| **SEAL-RAG (fixed)** | **73.0** [66.5, 79.0] | 97.6 | 80.4 | 1.93 | — | — | — |

