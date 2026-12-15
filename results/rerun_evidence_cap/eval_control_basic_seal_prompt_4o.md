# Evaluation: hotpotqa / gpt-4o / k=1 / L=None / ablation=none

- Run file: `results/rerun_evidence_cap/control_basic_seal_prompt_hotpotqa_4o_k1.jsonl` (1000 rows; commit `6c3c0bb`)
- Paired with: `seal_k_1_model_4_o.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_v_314-9eca2761`)
- Models seen: ['gpt-4o-2024-08-06']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (Self-RAG, 59.4%) with Holm p < 0.05 | diff -24.1 pp, Holm p = 3.2e-54 | report |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 72.8% -> new 35.3% (-37.5 pp) | report |

## Accuracy (judge)
Capped SEAL: **35.3%** (95% bootstrap CI 32.4–38.2), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 85.6 | 85.6 | 42.8 | 57.1 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 40.8 | 35.3 | -5.5 [-7.5, -3.6] | 24 / 79 | 5e-08 | 5e-08 |
| Self-RAG | 1000 | 59.4 | 35.3 | -24.1 [-27.1, -21.3] | 20 / 261 | 1.1e-54 | 3.2e-54 |
| CRAG | 1000 | 57.6 | 35.3 | -22.3 [-25.1, -19.5] | 20 / 243 | 7.2e-50 | 1.4e-49 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 72.8 | 35.3 | -37.5 [-40.8, -34.2] | 399 | 24 | 8.8e-89 |
| old \|E\| > k | 345 | 85.8 | 17.1 | -68.7 [-73.6, -63.8] | 240 | 3 | 3.4e-67 |
| old \|E\| <= k | 655 | 66.0 | 44.9 | -21.1 [-24.7, -17.4] | 159 | 21 | 2e-27 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 775 (771 in / 4 out) | 0.0020 | 0.7 | 1.0 |
| SEAL (old, released) | 11487 | 0.0315 | 17.2 | n/a |
| Basic RAG (released) | 267 | 0.0007 | 2.0 | n/a |
| Self-RAG (released) | 1583 | 0.0043 | 6.1 | n/a |
| CRAG (released) | 1130 | 0.0030 | 4.4 | n/a |

Total spend for this run: $3.8051 (judge $1.8350).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **0.0%**; questions with any such entity: **0/1000 (0.0%)**.
Ledger source: 0 rows from ranker-selected entities, 0 from all cached entities. Mean ledger size 0.0; mean pool size 1.00; mean repair loops 0.00.

## Errors / invalid judge outputs
None.
