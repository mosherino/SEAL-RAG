# Evaluation: hotpotqa / gpt-4.1-mini / k=1 / L=None / ablation=none

- Run file: `results/rerun_evidence_cap/control_basic_seal_prompt_hotpotqa_4.1-mini_k1.jsonl` (1000 rows; commit `6c3c0bb`)
- Paired with: `k_1__seal_k_1_model_4.1_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4.1_mini_v_316-9cbf4772`)
- Models seen: ['gpt-4.1-mini-2025-04-14']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 52.5%) with Holm p < 0.05 | diff -8.7 pp, Holm p = 8.5e-08 | report |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 70.7% -> new 43.8% (-26.9 pp) | report |

## Accuracy (judge)
Capped SEAL: **43.8%** (95% bootstrap CI 40.7–46.8), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 85.6 | 85.6 | 42.8 | 57.1 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 38.9 | 43.8 | +4.9 [+2.7, +7.1] | 88 / 39 | 1.6e-05 | 3.3e-05 |
| Self-RAG | 1000 | 49.2 | 43.8 | -5.4 [-7.9, -2.9] | 55 / 109 | 3e-05 | 3.3e-05 |
| CRAG | 1000 | 52.5 | 43.8 | -8.7 [-11.7, -5.7] | 79 / 166 | 2.8e-08 | 8.5e-08 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 70.7 | 43.8 | -26.9 [-30.2, -23.5] | 314 | 45 | 8.9e-51 |
| old \|E\| > k | 102 | 85.3 | 28.4 | -56.9 [-67.6, -46.1] | 60 | 2 | 8.5e-16 |
| old \|E\| <= k | 898 | 69.0 | 45.5 | -23.5 [-26.9, -20.2] | 254 | 43 | 1.4e-37 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 775 (771 in / 3 out) | 0.0003 | 0.7 | 1.0 |
| SEAL (old, released) | 12168 | 0.0052 | 13.7 | n/a |
| Basic RAG (released) | 270 | 0.0001 | 1.9 | n/a |
| Self-RAG (released) | 1663 | 0.0007 | 6.1 | n/a |
| CRAG (released) | 1063 | 0.0005 | 3.9 | n/a |

Total spend for this run: $2.1550 (judge $1.8410).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **0.0%**; questions with any such entity: **0/1000 (0.0%)**.
Ledger source: 0 rows from ranker-selected entities, 0 from all cached entities. Mean ledger size 0.0; mean pool size 1.00; mean repair loops 0.00.

## Errors / invalid judge outputs
None.
