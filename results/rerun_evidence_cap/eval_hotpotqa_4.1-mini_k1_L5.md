# Evaluation: hotpotqa / gpt-4.1-mini / k=1 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/hotpotqa_4.1-mini_k1_L5.jsonl` (1000 rows; commit `30a6289`)
- Paired with: `k_1__seal_k_1_model_4.1_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4.1_mini_v_316-9cbf4772`)
- Models seen: ['openai/gpt-4.1-mini']; judge: ['openai/gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 52.5%) with Holm p < 0.05 | diff +19.4 pp, Holm p = 2.2e-25 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 70.7% -> new 71.9% (+1.2 pp) | report |

## Accuracy (judge)
Capped SEAL: **71.9%** (95% bootstrap CI 69.1–74.7), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 90.4 | 90.4 | 45.2 | 60.3 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 38.9 | 71.9 | +33.0 [+29.6, +36.5] | 375 / 45 | 6.8e-66 | 2e-65 |
| Self-RAG | 1000 | 49.2 | 71.9 | +22.7 [+19.4, +26.0] | 279 / 52 | 1.1e-38 | 2.2e-38 |
| CRAG | 1000 | 52.5 | 71.9 | +19.4 [+15.9, +23.0] | 278 / 84 | 2.2e-25 | 2.2e-25 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 70.7 | 71.9 | +1.2 [-0.8, +3.1] | 43 | 55 | 0.27 |
| old \|E\| > k | 102 | 85.3 | 80.4 | -4.9 [-11.8, +1.0] | 8 | 3 | 0.23 |
| old \|E\| <= k | 898 | 69.0 | 70.9 | +1.9 [-0.2, +3.9] | 35 | 52 | 0.086 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 11611 (11203 in / 408 out) | 0.0051 | 13.8 | 7.3 |
| SEAL (old, released) | 12168 | 0.0052 | 13.7 | n/a |
| Basic RAG (released) | 270 | 0.0001 | 1.9 | n/a |
| Self-RAG (released) | 1663 | 0.0007 | 6.1 | n/a |
| CRAG (released) | 1063 | 0.0005 | 3.9 | n/a |

Total spend for this run: $6.9469 (judge $1.8126).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **38.1%**; questions with any such entity: **512/1000 (51.2%)**.
Ledger source: 935 rows from ranker-selected entities, 65 from all cached entities. Mean ledger size 1.8; mean pool size 1.76; mean repair loops 1.59.

## Errors / invalid judge outputs
None.
