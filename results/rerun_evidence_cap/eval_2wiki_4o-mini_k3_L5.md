# Evaluation: 2wiki / gpt-4o-mini / k=3 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/2wiki_4o-mini_k3_L5.jsonl` (200 rows; commit `ce9807c`)
- Paired with: `seal_rag_k_3_model_4o_mini.csv` (old SEAL column `seal_rag_200_k_3_model_4o_mini_v2-5526b439`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 56.0%) with Holm p < 0.05 | diff +15.0 pp, Holm p = 0.00029 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 64.0% -> new 71.0% (+7.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **71.0%** (95% bootstrap CI 64.5–77.0), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 2.08 | 3 | 0 (0.0%) | 0 | 93.6 | 64.7 | 84.1 | 87.0 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 50.0 | 71.0 | +21.0 [+14.0, +28.5] | 53 / 11 | 1e-07 | 3e-07 |
| Self-RAG | 200 | 51.5 | 71.0 | +19.5 [+11.5, +27.5] | 55 / 16 | 3.8e-06 | 7.5e-06 |
| CRAG | 200 | 56.0 | 71.0 | +15.0 [+7.5, +22.5] | 48 / 18 | 0.00029 | 0.00029 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 64.0 | 71.0 | +7.0 [+2.5, +12.0] | 5 | 19 | 0.0066 |
| old \|E\| > k | 0 | nan | nan | +nan [+nan, +nan] | 0 | 0 | nan |
| old \|E\| <= k | 200 | 64.0 | 71.0 | +7.0 [+2.5, +12.0] | 5 | 19 | 0.0066 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 22011 (21578 in / 432 out) | 0.0035 | 14.3 | 12.1 |
| SEAL (old, released) | 21680 | 0.0033 | 17.7 | n/a |
| Basic RAG (released) | 568 | 0.0001 | 1.8 | n/a |
| Self-RAG (released) | 4358 | 0.0007 | 10.8 | n/a |
| CRAG (released) | 2005 | 0.0003 | 7.6 | n/a |

Total spend for this run: $1.0528 (judge $0.3536).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **64.6%**; questions with any such entity: **157/200 (78.5%)**.
Ledger source: 184 rows from ranker-selected entities, 16 from all cached entities. Mean ledger size 1.8; mean pool size 5.22; mean repair loops 2.35.

## Errors / invalid judge outputs
None.
