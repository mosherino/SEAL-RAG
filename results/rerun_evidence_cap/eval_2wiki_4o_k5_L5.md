# Evaluation: 2wiki / gpt-4o / k=5 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/2wiki_4o_k5_L5.jsonl` (200 rows; commit `ef62fb9`)
- Paired with: `seal_rag_k_5_model_4o.csv` (old SEAL column `seal_rag_200_k_5_model_4o_v12-ee7046b6`)
- Models seen: ['gpt-4o-2024-08-06']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 64.5%) with Holm p < 0.05 | diff +8.5 pp, Holm p = 0.024 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 74.5% -> new 73.0% (-1.5 pp) | report |

## Accuracy (judge)
Capped SEAL: **73.0%** (95% bootstrap CI 66.5–79.0), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.93 | 4 | 0 (0.0%) | 0 | 97.6 | 37.9 | 80.4 | 86.2 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 63.0 | 73.0 | +10.0 [+4.0, +16.5] | 31 / 11 | 0.0029 | 0.0058 |
| Self-RAG | 200 | 60.0 | 73.0 | +13.0 [+6.5, +19.5] | 36 / 10 | 0.00016 | 0.00047 |
| CRAG | 200 | 64.5 | 73.0 | +8.5 [+1.5, +15.5] | 34 / 17 | 0.024 | 0.024 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 74.5 | 73.0 | -1.5 [-5.5, +2.5] | 10 | 7 | 0.63 |
| old \|E\| > k | 0 | nan | nan | +nan [+nan, +nan] | 0 | 0 | nan |
| old \|E\| <= k | 200 | 74.5 | 73.0 | -1.5 [-5.5, +2.5] | 10 | 7 | 0.63 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 21427 (20976 in / 451 out) | 0.0569 | 11.6 | 12.1 |
| SEAL (old, released) | 21116 | 0.0537 | 11.0 | n/a |
| Basic RAG (released) | 846 | 0.0022 | 1.8 | n/a |
| Self-RAG (released) | 5872 | 0.0152 | 12.4 | n/a |
| CRAG (released) | 3308 | 0.0086 | 8.5 | n/a |

Total spend for this run: $11.7459 (judge $0.3564).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **7.8%**; questions with any such entity: **28/200 (14.0%)**.
Ledger source: 196 rows from ranker-selected entities, 4 from all cached entities. Mean ledger size 2.0; mean pool size 7.29; mean repair loops 0.98.

## Errors / invalid judge outputs
None.
