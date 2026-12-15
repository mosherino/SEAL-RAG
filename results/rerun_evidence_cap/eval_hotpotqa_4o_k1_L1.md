# Evaluation: hotpotqa / gpt-4o / k=1 / L=1 / ablation=none

- Run file: `results/rerun_evidence_cap/hotpotqa_4o_k1_L1.jsonl` (1000 rows; commit `6c3c0bb`)
- Paired with: `seal_k_1_model_4_o.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_v_314-9eca2761`)
- Models seen: ['gpt-4o-2024-08-06']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (Self-RAG, 59.4%) with Holm p < 0.05 | diff +7.4 pp, Holm p = 9.9e-06 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 72.8% -> new 66.8% (-6.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **66.8%** (95% bootstrap CI 63.9–69.7), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 89.0 | 89.0 | 44.5 | 59.3 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 40.8 | 66.8 | +26.0 [+22.6, +29.3] | 308 / 48 | 1.4e-47 | 4.2e-47 |
| Self-RAG | 1000 | 59.4 | 66.8 | +7.4 [+4.2, +10.6] | 175 / 101 | 9.9e-06 | 9.9e-06 |
| CRAG | 1000 | 57.6 | 66.8 | +9.2 [+5.8, +12.6] | 197 / 105 | 1.3e-07 | 2.6e-07 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 72.8 | 66.8 | -6.0 [-8.1, -3.9] | 89 | 29 | 2.8e-08 |
| old \|E\| > k | 345 | 85.8 | 75.7 | -10.1 [-13.9, -6.7] | 40 | 5 | 7.9e-08 |
| old \|E\| <= k | 655 | 66.0 | 62.1 | -3.8 [-6.4, -1.4] | 49 | 24 | 0.0046 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 8707 (8421 in / 286 out) | 0.0239 | 7.8 | 5.8 |
| SEAL (old, released) | 11487 | 0.0315 | 17.2 | n/a |
| Basic RAG (released) | 267 | 0.0007 | 2.0 | n/a |
| Self-RAG (released) | 1583 | 0.0043 | 6.1 | n/a |
| CRAG (released) | 1130 | 0.0030 | 4.4 | n/a |

Total spend for this run: $25.8683 (judge $1.8152).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **17.5%**; questions with any such entity: **338/1000 (33.8%)**.
Ledger source: 918 rows from ranker-selected entities, 82 from all cached entities. Mean ledger size 1.5; mean pool size 1.52; mean repair loops 0.61.

## Errors / invalid judge outputs
None.
