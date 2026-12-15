# Evaluation: 2wiki / gpt-4o-mini / k=1 / L=5 / ablation=no_ledger

- Run file: `results/rerun_evidence_cap/abl_no_ledger_2wiki_4o-mini_k1_L5.jsonl` (200 rows; commit `ce9807c`)
- Paired with: `seal_rag_k_1_model_4o_mini.csv` (old SEAL column `seal_rag_200_k_1_model_4o_mini_v2-7489ec26`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 30.5%) with Holm p < 0.05 | diff +10.0 pp, Holm p = 0.024 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 61.5% -> new 40.5% (-21.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **40.5%** (95% bootstrap CI 33.5–47.0), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 95.0 | 95.0 | 42.8 | 58.3 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 18.5 | 40.5 | +22.0 [+14.0, +30.0] | 58 / 14 | 1.6e-07 | 4.9e-07 |
| Self-RAG | 200 | 25.5 | 40.5 | +15.0 [+6.5, +23.5] | 55 / 25 | 0.0011 | 0.0021 |
| CRAG | 200 | 30.5 | 40.5 | +10.0 [+1.5, +18.5] | 46 / 26 | 0.024 | 0.024 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 61.5 | 40.5 | -21.0 [-28.0, -13.5] | 53 | 11 | 1e-07 |
| old \|E\| > k | 21 | 76.2 | 14.3 | -61.9 [-81.0, -42.9] | 13 | 0 | 0.00024 |
| old \|E\| <= k | 179 | 59.8 | 43.6 | -16.2 [-23.5, -8.9] | 40 | 11 | 5.7e-05 |

## Paired comparison vs `pilot_2wiki_4o-mini_k1_L5.jsonl` (ablation: none)
| n | this run | compare run | diff (pp) [95% CI] | this-only / compare-only correct | McNemar p |
|---|---|---|---|---|---|
| 200 | 40.5 | 66.0 | -25.5 [-33.0, -18.0] | 9 / 60 | 2.2e-10 |
Compare run: mean tokens 16016, mean \|E\| 1.00, mean loops 2.77.

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 15880 (15501 in / 379 out) | 0.0026 | 14.6 | 9.6 |
| SEAL (old, released) | 15443 | 0.0024 | 17.9 | n/a |
| Basic RAG (released) | 293 | 0.0000 | 1.8 | n/a |
| Self-RAG (released) | 2037 | 0.0003 | 7.7 | n/a |
| CRAG (released) | 774 | 0.0001 | 5.3 | n/a |

Total spend for this run: $0.8711 (judge $0.3606).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **66.9%**; questions with any such entity: **145/200 (72.5%)**.
Ledger source: 169 rows from ranker-selected entities, 31 from all cached entities. Mean ledger size 1.5; mean pool size 2.26; mean repair loops 2.75.

## Errors / invalid judge outputs
None.
