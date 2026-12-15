# Evaluation: 2wiki / gpt-4o / k=1 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/pilotB_2wiki_4o_k1_L5.jsonl` (200 rows; commit `8d4b00b`)
- Paired with: `seal_rag_k_1_model_4o.csv` (old SEAL column `seal_rag_200_k_1_model_4o-3aba8ef8`)
- Models seen: ['gpt-4o-2024-08-06']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (Self-RAG, 36.5%) with Holm p < 0.05 | diff +38.5 pp, Holm p = 5.1e-19 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 76.0% -> new 75.0% (-1.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **75.0%** (95% bootstrap CI 69.0–81.0), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 95.5 | 95.5 | 42.9 | 58.5 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 14.5 | 75.0 | +60.5 [+53.0, +67.5] | 125 / 4 | 3.3e-32 | 1e-31 |
| Self-RAG | 200 | 36.5 | 75.0 | +38.5 [+31.0, +46.0] | 82 / 5 | 5.1e-19 | 5.1e-19 |
| CRAG | 200 | 28.5 | 75.0 | +46.5 [+38.5, +54.5] | 101 / 8 | 1.3e-21 | 2.5e-21 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 76.0 | 75.0 | -1.0 [-4.0, +2.0] | 6 | 4 | 0.75 |
| old \|E\| > k | 134 | 88.8 | 88.8 | +0.0 [-3.0, +3.0] | 2 | 2 | 1 |
| old \|E\| <= k | 66 | 50.0 | 47.0 | -3.0 [-10.6, +4.5] | 4 | 2 | 0.69 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 13939 (13537 in / 402 out) | 0.0379 | 11.1 | 8.4 |
| SEAL (old, released) | 14220 | 0.0390 | 16.1 | n/a |
| Basic RAG (released) | 292 | 0.0008 | 1.8 | n/a |
| Self-RAG (released) | 2049 | 0.0063 | 8.1 | n/a |
| CRAG (released) | 740 | 0.0020 | 3.6 | n/a |

Total spend for this run: $7.9270 (judge $0.3553).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **39.7%**; questions with any such entity: **136/200 (68.0%)**.
Ledger source: 190 rows from ranker-selected entities, 10 from all cached entities. Mean ledger size 1.9; mean pool size 2.24; mean repair loops 1.83.

## Errors / invalid judge outputs
None.
