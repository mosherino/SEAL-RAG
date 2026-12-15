# Evaluation: hotpotqa / gpt-4o-mini / k=1 / L=5 / ablation=no_ledger

- Run file: `results/rerun_evidence_cap/hotpotqa_4o-mini_k1_L5_noledger.jsonl` (1000 rows; commit `6c3c0bb`)
- Paired with: `k_1__seal_k_1_model_4_o_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_mini_v_315-6cc06d2d`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 54.9%) with Holm p < 0.05 | diff +3.5 pp, Holm p = 0.039 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 62.0% -> new 58.4% (-3.6 pp) | report |

## Accuracy (judge)
Capped SEAL: **58.4%** (95% bootstrap CI 55.3–61.5), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 88.9 | 88.9 | 44.5 | 59.3 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 41.4 | 58.4 | +17.0 [+14.0, +20.0] | 214 / 44 | 5.4e-28 | 1.6e-27 |
| Self-RAG | 997 | 48.2 | 58.5 | +10.2 [+7.1, +13.3] | 181 / 79 | 2.2e-10 | 4.4e-10 |
| CRAG | 1000 | 54.9 | 58.4 | +3.5 [+0.3, +6.7] | 154 / 119 | 0.039 | 0.039 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 62.0 | 58.4 | -3.6 [-6.0, -1.1] | 98 | 62 | 0.0055 |
| old \|E\| > k | 25 | 88.0 | 56.0 | -32.0 [-52.0, -16.0] | 8 | 0 | 0.0078 |
| old \|E\| <= k | 975 | 61.3 | 58.5 | -2.9 [-5.3, -0.3] | 90 | 62 | 0.028 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 11212 (10920 in / 292 out) | 0.0018 | 13.4 | 7.4 |
| SEAL (old, released) | 11342 | 0.0018 | 12.3 | n/a |
| Basic RAG (released) | 268 | 0.0000 | 1.9 | n/a |
| Self-RAG (released) | 1642 | 0.0003 | 10.9 | n/a |
| CRAG (released) | 1267 | 0.0002 | 4.5 | n/a |

Total spend for this run: $3.6419 (judge $1.8287).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **61.4%**; questions with any such entity: **649/1000 (64.9%)**.
Ledger source: 871 rows from ranker-selected entities, 129 from all cached entities. Mean ledger size 1.4; mean pool size 1.62; mean repair loops 1.85.

## Errors / invalid judge outputs
None.
