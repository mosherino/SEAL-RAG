# Evaluation: hotpotqa / gpt-4o-mini / k=1 / L=0 / ablation=no_ledger

- Run file: `results/rerun_evidence_cap/hotpotqa_4o-mini_k1_L0_noledger.jsonl` (1000 rows; commit `6c3c0bb`)
- Paired with: `k_1__seal_k_1_model_4_o_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_mini_v_315-6cc06d2d`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 54.9%) with Holm p < 0.05 | diff -17.4 pp, Holm p = 3.4e-31 | report |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 62.0% -> new 37.5% (-24.5 pp) | report |

## Accuracy (judge)
Capped SEAL: **37.5%** (95% bootstrap CI 34.5–40.6), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 85.5 | 85.5 | 42.8 | 57.0 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 41.4 | 37.5 | -3.9 [-5.8, -2.1] | 25 / 64 | 4.3e-05 | 4.3e-05 |
| Self-RAG | 997 | 48.2 | 37.6 | -10.6 [-13.1, -8.1] | 32 / 138 | 6.9e-17 | 1.4e-16 |
| CRAG | 1000 | 54.9 | 37.5 | -17.4 [-20.2, -14.6] | 34 / 208 | 1.1e-31 | 3.4e-31 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 62.0 | 37.5 | -24.5 [-27.7, -21.3] | 284 | 39 | 4.4e-47 |
| old \|E\| > k | 25 | 88.0 | 36.0 | -52.0 [-72.0, -32.0] | 13 | 0 | 0.00024 |
| old \|E\| <= k | 975 | 61.3 | 37.5 | -23.8 [-27.1, -20.6] | 271 | 39 | 6.6e-44 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 5262 (5105 in / 157 out) | 0.0009 | 5.9 | 4.0 |
| SEAL (old, released) | 11342 | 0.0018 | 12.3 | n/a |
| Basic RAG (released) | 268 | 0.0000 | 1.9 | n/a |
| Self-RAG (released) | 1642 | 0.0003 | 10.9 | n/a |
| CRAG (released) | 1267 | 0.0002 | 4.5 | n/a |

Total spend for this run: $2.6991 (judge $1.8394).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **44.9%**; questions with any such entity: **449/1000 (44.9%)**.
Ledger source: 691 rows from ranker-selected entities, 309 from all cached entities. Mean ledger size 0.9; mean pool size 1.00; mean repair loops 0.00.

## Errors / invalid judge outputs
None.
