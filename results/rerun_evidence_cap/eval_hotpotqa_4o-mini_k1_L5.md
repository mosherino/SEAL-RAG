# Evaluation: hotpotqa / gpt-4o-mini / k=1 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/hotpotqa_4o-mini_k1_L5.jsonl` (1000 rows; commit `b7e414a`)
- Paired with: `k_1__seal_k_1_model_4_o_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_mini_v_315-6cc06d2d`)
- Models seen: ['openai/gpt-4o-mini-2024-07-18']; judge: ['openai/gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 54.9%) with Holm p < 0.05 | diff +8.6 pp, Holm p = 3.4e-07 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 62.0% -> new 63.5% (+1.5 pp) | report |

## Accuracy (judge)
Capped SEAL: **63.5%** (95% bootstrap CI 60.6–66.6), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 89.5 | 89.5 | 44.8 | 59.7 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 41.4 | 63.5 | +22.1 [+18.8, +25.3] | 268 / 47 | 9.9e-39 | 3e-38 |
| Self-RAG | 997 | 48.2 | 63.4 | +15.1 [+11.9, +18.4] | 218 / 67 | 8.1e-20 | 1.6e-19 |
| CRAG | 1000 | 54.9 | 63.5 | +8.6 [+5.4, +11.9] | 184 / 98 | 3.4e-07 | 3.4e-07 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 62.0 | 63.5 | +1.5 [-0.3, +3.3] | 34 | 49 | 0.12 |
| old \|E\| > k | 25 | 88.0 | 88.0 | +0.0 [+0.0, +0.0] | 0 | 0 | 1 |
| old \|E\| <= k | 975 | 61.3 | 62.9 | +1.5 [-0.3, +3.4] | 34 | 49 | 0.12 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 11201 (10909 in / 292 out) | 0.0018 | 13.9 | 7.3 |
| SEAL (old, released) | 11342 | 0.0018 | 12.3 | n/a |
| Basic RAG (released) | 268 | 0.0000 | 1.9 | n/a |
| Self-RAG (released) | 1642 | 0.0003 | 10.9 | n/a |
| CRAG (released) | 1267 | 0.0002 | 4.5 | n/a |

Total spend for this run: $3.6260 (judge $1.8145).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **63.0%**; questions with any such entity: **660/1000 (66.0%)**.
Ledger source: 879 rows from ranker-selected entities, 121 from all cached entities. Mean ledger size 1.4; mean pool size 1.62; mean repair loops 1.80.

## Errors / invalid judge outputs
None.
