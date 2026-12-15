# Paired replace vs append (one SEAL run, two answers) — 2WikiMultiHopQA, 200 questions, L = 5

Controller gpt-4o-mini; the append answer is generated from the same final state as the replace answer, so retrieval, micro-queries, ledger and repair reasoning are identical. Exact McNemar; paired bootstrap 95% CI (10,000 resamples, seed 20250101). Primary test (pre-registered): gemma3:4b row, replace wins if p < 0.05.

| Setting | n | Replace | Append | Replace − Append [95% CI] | replace-only / append-only correct | p | passages replace (mean/max) | passages append (mean/max) | set precision R / A | recall R / A | "I don't know" R / A | run $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| k=1 · answer step gpt-4o-mini | 200 | 65.0 | 67.0 | -2.0 [-4.5, +0.0] | 1 / 5 | 0.22 | 1.00 / 1 | 2.28 / 6 | 94.0 / 92.7 | 42.2 / 88.6 | 50 / 43 | 1.26 |
| k=5 · answer step gpt-4o-mini | 200 | 72.5 | 72.5 | +0.0 [-2.0, +2.0] | 2 / 2 | 1 | 2.05 / 4 | 8.62 / 22 | 94.9 / 30.1 | 83.6 / 96.8 | 37 / 38 | 1.72 |
| k=5 · answer step gemma3:4b | 200 | 67.0 | 58.0 | +9.0 [+4.5, +14.0] | 21 / 3 | 0.00028 | 2.10 / 5 | 8.46 / 25 | 94.9 / 30.3 | 85.4 / 97.1 | 17 / 29 | 1.61 |
