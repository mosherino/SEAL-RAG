# Evaluation: hotpotqa / gpt-4o-mini / k=1 / L=None / ablation=none

- Run file: `results/rerun_evidence_cap/control_basic_seal_prompt_hotpotqa_4o-mini_k1.jsonl` (1000 rows; commit `6c3c0bb`)
- Paired with: `k_1__seal_k_1_model_4_o_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_mini_v_315-6cc06d2d`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 54.9%) with Holm p < 0.05 | diff -17.6 pp, Holm p = 1.1e-31 | report |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 62.0% -> new 37.3% (-24.7 pp) | report |

## Accuracy (judge)
Capped SEAL: **37.3%** (95% bootstrap CI 34.3–40.4), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 85.6 | 85.6 | 42.8 | 57.1 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 41.4 | 37.3 | -4.1 [-5.9, -2.3] | 22 / 63 | 9.8e-06 | 9.8e-06 |
| Self-RAG | 997 | 48.2 | 37.4 | -10.8 [-13.2, -8.3] | 30 / 138 | 9.4e-18 | 1.9e-17 |
| CRAG | 1000 | 54.9 | 37.3 | -17.6 [-20.4, -14.8] | 34 / 210 | 3.8e-32 | 1.1e-31 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 62.0 | 37.3 | -24.7 [-27.8, -21.5] | 286 | 39 | 1.4e-47 |
| old \|E\| > k | 25 | 88.0 | 36.0 | -52.0 [-72.0, -32.0] | 13 | 0 | 0.00024 |
| old \|E\| <= k | 975 | 61.3 | 37.3 | -24.0 [-27.3, -20.8] | 273 | 39 | 2.1e-44 |

## Paired comparison vs `hotpotqa_4o-mini_k1_L5.jsonl` (ablation: none)
| n | this run | compare run | diff (pp) [95% CI] | this-only / compare-only correct | McNemar p |
|---|---|---|---|---|---|
| 1000 | 37.3 | 63.5 | -26.2 [-29.3, -23.1] | 27 / 289 | 1.5e-56 |
Compare run: mean tokens 11201, mean \|E\| 1.00, mean loops 1.80.

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 776 (771 in / 4 out) | 0.0001 | 0.7 | 1.0 |
| SEAL (old, released) | 11342 | 0.0018 | 12.3 | n/a |
| Basic RAG (released) | 268 | 0.0000 | 1.9 | n/a |
| Self-RAG (released) | 1642 | 0.0003 | 10.9 | n/a |
| CRAG (released) | 1267 | 0.0002 | 4.5 | n/a |

Total spend for this run: $1.9600 (judge $1.8417).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **0.0%**; questions with any such entity: **0/1000 (0.0%)**.
Ledger source: 0 rows from ranker-selected entities, 0 from all cached entities. Mean ledger size 0.0; mean pool size 1.00; mean repair loops 0.00.

## Errors / invalid judge outputs
None.
