# Evaluation: hotpotqa / gpt-4.1 / k=1 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/hotpotqa_4.1_k1_L5.jsonl` (1000 rows; commit `22a8f1c`)
- Paired with: `k_1__seal_k_1_model_4.1.csv` (old SEAL column `seal_rag_k_1_model_gpt-4.1_max_loop_5_v_8-aee72dfa`)
- Models seen: ['gpt-4.1-2025-04-14']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (Self-RAG, 63.3%) with Holm p < 0.05 | diff +8.1 pp, Holm p = 1.1e-06 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 73.0% -> new 71.4% (-1.6 pp) | report |

## Accuracy (judge)
Capped SEAL: **71.4%** (95% bootstrap CI 68.6–74.1), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 90.9 | 90.9 | 45.5 | 60.6 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 40.0 | 71.4 | +31.4 [+27.9, +34.9] | 360 / 46 | 1.7e-61 | 5.2e-61 |
| Self-RAG | 1000 | 63.3 | 71.4 | +8.1 [+4.9, +11.3] | 177 / 96 | 1.1e-06 | 1.1e-06 |
| CRAG | 1000 | 57.9 | 71.4 | +13.5 [+10.2, +16.9] | 220 / 85 | 6e-15 | 1.2e-14 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 73.0 | 71.4 | -1.6 [-3.6, +0.4] | 60 | 44 | 0.14 |
| old \|E\| > k | 443 | 88.9 | 81.3 | -7.7 [-10.6, -4.7] | 40 | 6 | 3.1e-07 |
| old \|E\| <= k | 557 | 60.3 | 63.6 | +3.2 [+0.5, +5.9] | 20 | 38 | 0.025 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 13914 (13203 in / 712 out) | 0.0321 | 13.5 | 7.9 |
| SEAL (old, released) | 13739 | 0.0312 | 23.8 | n/a |
| Basic RAG (released) | 268 | 0.0006 | 2.0 | n/a |
| Self-RAG (released) | 1567 | 0.0034 | 6.1 | n/a |
| CRAG (released) | 1066 | 0.0023 | 4.5 | n/a |

Total spend for this run: $33.9301 (judge $1.8060).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **24.3%**; questions with any such entity: **475/1000 (47.5%)**.
Ledger source: 989 rows from ranker-selected entities, 11 from all cached entities. Mean ledger size 1.8; mean pool size 2.10; mean repair loops 1.58.

## Errors / invalid judge outputs
None.
