# Evaluation: hotpotqa / gpt-4.1-mini / k=1 / L=1 / ablation=none

- Run file: `results/rerun_evidence_cap/hotpotqa_4.1-mini_k1_L1.jsonl` (1000 rows; commit `a4cf630`)
- Paired with: `k_1__seal_k_1_model_4.1_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4.1_mini_v_316-9cbf4772`)
- Models seen: ['gpt-4.1-mini-2025-04-14']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 52.5%) with Holm p < 0.05 | diff +12.9 pp, Holm p = 2.3e-12 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 70.7% -> new 65.4% (-5.3 pp) | report |

## Accuracy (judge)
Capped SEAL: **65.4%** (95% bootstrap CI 62.4–68.4), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 88.4 | 88.4 | 44.2 | 58.9 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 38.9 | 65.4 | +26.5 [+23.1, +29.9] | 315 / 50 | 4e-48 | 1.2e-47 |
| Self-RAG | 1000 | 49.2 | 65.4 | +16.2 [+13.1, +19.4] | 221 / 59 | 3.4e-23 | 6.7e-23 |
| CRAG | 1000 | 52.5 | 65.4 | +12.9 [+9.4, +16.4] | 235 / 106 | 2.3e-12 | 2.3e-12 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 70.7 | 65.4 | -5.3 [-7.5, -3.1] | 91 | 38 | 3.5e-06 |
| old \|E\| > k | 102 | 85.3 | 72.5 | -12.7 [-19.6, -5.9] | 14 | 1 | 0.00098 |
| old \|E\| <= k | 898 | 69.0 | 64.6 | -4.5 [-6.8, -2.2] | 77 | 37 | 0.00023 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 9166 (8843 in / 323 out) | 0.0041 | 8.4 | 6.0 |
| SEAL (old, released) | 12168 | 0.0052 | 13.7 | n/a |
| Basic RAG (released) | 270 | 0.0001 | 1.9 | n/a |
| Self-RAG (released) | 1663 | 0.0007 | 6.1 | n/a |
| CRAG (released) | 1063 | 0.0005 | 3.9 | n/a |

Total spend for this run: $5.8661 (judge $1.8117).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **51.0%**; questions with any such entity: **595/1000 (59.5%)**.
Ledger source: 894 rows from ranker-selected entities, 106 from all cached entities. Mean ledger size 1.7; mean pool size 1.56; mean repair loops 0.70.

## Errors / invalid judge outputs
None.
