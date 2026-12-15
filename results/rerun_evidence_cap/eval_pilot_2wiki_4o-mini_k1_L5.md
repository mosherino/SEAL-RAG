# Evaluation: 2wiki / gpt-4o-mini / k=1 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/pilot_2wiki_4o-mini_k1_L5.jsonl` (200 rows; commit `8d4b00b`)
- Paired with: `seal_rag_k_1_model_4o_mini.csv` (old SEAL column `seal_rag_200_k_1_model_4o_mini_v2-7489ec26`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 30.5%) with Holm p < 0.05 | diff +35.5 pp, Holm p = 1.4e-13 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 61.5% -> new 66.0% (+4.5 pp) | report |

## Accuracy (judge)
Capped SEAL: **66.0%** (95% bootstrap CI 59.5–72.5), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 95.5 | 95.5 | 42.9 | 58.5 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 18.5 | 66.0 | +47.5 [+39.5, +55.5] | 103 / 8 | 3.7e-22 | 1.1e-21 |
| Self-RAG | 200 | 25.5 | 66.0 | +40.5 [+32.5, +48.5] | 91 / 10 | 1.7e-17 | 3.4e-17 |
| CRAG | 200 | 30.5 | 66.0 | +35.5 [+27.0, +44.0] | 85 / 14 | 1.4e-13 | 1.4e-13 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 61.5 | 66.0 | +4.5 [+0.0, +9.5] | 8 | 17 | 0.11 |
| old \|E\| > k | 21 | 76.2 | 85.7 | +9.5 [+0.0, +23.8] | 0 | 2 | 0.5 |
| old \|E\| <= k | 179 | 59.8 | 63.7 | +3.9 [-1.1, +9.5] | 8 | 15 | 0.21 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 16016 (15641 in / 376 out) | 0.0026 | 14.9 | 9.7 |
| SEAL (old, released) | 15443 | 0.0024 | 17.9 | n/a |
| Basic RAG (released) | 293 | 0.0000 | 1.8 | n/a |
| Self-RAG (released) | 2037 | 0.0003 | 7.7 | n/a |
| CRAG (released) | 774 | 0.0001 | 5.3 | n/a |

Total spend for this run: $0.8692 (judge $0.3550).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **70.2%**; questions with any such entity: **153/200 (76.5%)**.
Ledger source: 170 rows from ranker-selected entities, 30 from all cached entities. Mean ledger size 1.5; mean pool size 2.25; mean repair loops 2.77.

## Errors / invalid judge outputs
None.
