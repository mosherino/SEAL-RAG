# Evaluation: 2wiki / gpt-4o / k=3 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/2wiki_4o_k3_L5.jsonl` (200 rows; commit `ce9807c`)
- Paired with: `seal_rag_k_3_model_4o.csv` (old SEAL column `seal_rag_200_k_3_model_4o_v6-1a1c278d`)
- Models seen: ['gpt-4o-2024-08-06']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 60.0%) with Holm p < 0.05 | diff +14.5 pp, Holm p = 0.00011 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 76.5% -> new 74.5% (-2.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **74.5%** (95% bootstrap CI 68.5–80.5), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.80 | 3 | 0 (0.0%) | 0 | 97.9 | 59.0 | 76.5 | 83.9 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 56.0 | 74.5 | +18.5 [+11.0, +26.0] | 51 / 14 | 4.5e-06 | 1.3e-05 |
| Self-RAG | 200 | 56.5 | 74.5 | +18.0 [+10.5, +25.5] | 49 / 13 | 4.8e-06 | 1.3e-05 |
| CRAG | 200 | 60.0 | 74.5 | +14.5 [+7.5, +21.5] | 42 / 13 | 0.00011 | 0.00011 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 76.5 | 74.5 | -2.0 [-6.0, +2.0] | 11 | 7 | 0.48 |
| old \|E\| > k | 22 | 95.5 | 86.4 | -9.1 [-22.7, +0.0] | 2 | 0 | 0.5 |
| old \|E\| <= k | 178 | 74.2 | 73.0 | -1.1 [-5.6, +3.4] | 9 | 7 | 0.8 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 16276 (15887 in / 389 out) | 0.0436 | 10.2 | 9.5 |
| SEAL (old, released) | 15957 | 0.0420 | 10.7 | n/a |
| Basic RAG (released) | 567 | 0.0015 | 1.8 | n/a |
| Self-RAG (released) | 4003 | 0.0106 | 9.8 | n/a |
| CRAG (released) | 2029 | 0.0054 | 7.0 | n/a |

Total spend for this run: $9.0752 (judge $0.3541).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **8.0%**; questions with any such entity: **34/200 (17.0%)**.
Ledger source: 193 rows from ranker-selected entities, 7 from all cached entities. Mean ledger size 1.9; mean pool size 4.62; mean repair loops 1.06.

## Errors / invalid judge outputs
None.
