# Controlled distractor test (2WikiMultiHopQA, 200 questions)

Reader sees all gold passages + N hard distractors (top-ranked non-gold passages from `seal-2wiki-v1`), shuffled with a fixed seed. Basic RAG prompt. Judge: gpt-4o.

## Accuracy (%) by number of distractors [95% bootstrap CI]

| Reader | N=0 | N=2 | N=4 | N=8 | N=16 |
|---|---|---|---|---|---|
| gpt-4o | 88.0 [83.5, 92.0] | 80.0 [74.5, 85.5] | 79.0 [73.0, 84.5] | 76.5 [70.5, 82.0] | 77.0 [71.0, 82.5] |
| gemma3:4b | 53.5 [46.5, 60.5] | 41.5 [35.0, 48.5] | 35.5 [29.0, 42.0] | 30.5 [24.0, 37.0] | 25.0 [19.0, 31.0] |
| gpt-4o-mini | 80.0 [74.5, 85.0] | 68.0 [61.5, 74.5] | 64.0 [57.0, 70.5] | 65.5 [59.0, 72.0] | 60.5 [53.5, 67.0] |

Mean reader prompt tokens: N=0: 501; N=2: 771; N=4: 1022; N=8: 1520; N=16: 2577

## Pre-registered test: N=16 vs N=0 (exact McNemar, Holm across readers)

| Reader | n | acc N=0 | acc N=16 | diff (pp) [95% CI] | lost / gained | p raw | p Holm | Dilution shown? |
|---|---|---|---|---|---|---|---|---|
| gpt-4o | 200 | 88.0 | 77.0 | -11.0 [-16.0, -6.5] | 24 / 2 | 1e-05 | 1e-05 | **YES** |
| gemma3:4b | 200 | 53.5 | 25.0 | -28.5 [-37.0, -20.0] | 74 / 17 | 1.2e-09 | 3.6e-09 | **YES** |
| gpt-4o-mini | 200 | 80.0 | 60.5 | -19.5 [-26.5, -12.5] | 48 / 9 | 1.5e-07 | 3e-07 | **YES** |

Rows: 3000; errors: 0; invalid judge: 0; total cost $8.98.
