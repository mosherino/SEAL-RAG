# Evaluation: hotpotqa / gpt-4o / k=1 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/hotpotqa_4o_k1_L5.jsonl` (1000 rows; commit `30a6289`)
- Paired with: `seal_k_1_model_4_o.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_v_314-9eca2761`)
- Models seen: ['gpt-4o-2024-08-06', 'openai/gpt-4o-2024-08-06']; judge: ['gpt-4o-2024-08-06', 'openai/gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (Self-RAG, 59.4%) with Holm p < 0.05 | diff +13.7 pp, Holm p = 7.1e-16 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 72.8% -> new 73.1% (+0.3 pp) | report |

## Accuracy (judge)
Capped SEAL: **73.1%** (95% bootstrap CI 70.3–75.8), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 90.8 | 90.8 | 45.4 | 60.5 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 40.8 | 73.1 | +32.3 [+28.9, +35.7] | 354 / 31 | 1.4e-70 | 4.1e-70 |
| Self-RAG | 1000 | 59.4 | 73.1 | +13.7 [+10.4, +17.0] | 216 / 79 | 7.1e-16 | 7.1e-16 |
| CRAG | 1000 | 57.6 | 73.1 | +15.5 [+12.3, +18.8] | 229 / 74 | 1.4e-19 | 2.7e-19 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 72.8 | 73.1 | +0.3 [-1.6, +2.2] | 43 | 46 | 0.83 |
| old \|E\| > k | 345 | 85.8 | 82.9 | -2.9 [-6.1, +0.3] | 21 | 11 | 0.11 |
| old \|E\| <= k | 655 | 66.0 | 67.9 | +2.0 [-0.2, +4.3] | 22 | 35 | 0.11 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 11045 (10721 in / 323 out) | 0.0300 | 24.4 | 7.2 |
| SEAL (old, released) | 11487 | 0.0315 | 17.2 | n/a |
| Basic RAG (released) | 267 | 0.0007 | 2.0 | n/a |
| Self-RAG (released) | 1583 | 0.0043 | 6.1 | n/a |
| CRAG (released) | 1130 | 0.0030 | 4.4 | n/a |

Total spend for this run: $32.3654 (judge $1.8078).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **20.8%**; questions with any such entity: **392/1000 (39.2%)**.
Ledger source: 955 rows from ranker-selected entities, 45 from all cached entities. Mean ledger size 1.6; mean pool size 1.78; mean repair loops 1.68.

## Errors / invalid judge outputs
None.
