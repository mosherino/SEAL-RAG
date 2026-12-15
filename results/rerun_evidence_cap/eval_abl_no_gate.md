# Evaluation: 2wiki / gpt-4o-mini / k=1 / L=5 / ablation=no_gate

- Run file: `results/rerun_evidence_cap/abl_no_gate_2wiki_4o-mini_k1_L5.jsonl` (200 rows; commit `ce9807c`)
- Paired with: `seal_rag_k_1_model_4o_mini.csv` (old SEAL column `seal_rag_200_k_1_model_4o_mini_v2-7489ec26`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 30.5%) with Holm p < 0.05 | diff +34.0 pp, Holm p = 2.6e-12 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 61.5% -> new 64.5% (+3.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **64.5%** (95% bootstrap CI 57.5–71.0), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 94.5 | 94.5 | 42.5 | 57.9 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 18.5 | 64.5 | +46.0 [+38.0, +54.0] | 100 / 8 | 2.4e-21 | 7.1e-21 |
| Self-RAG | 200 | 25.5 | 64.5 | +39.0 [+31.0, +47.0] | 88 / 10 | 9.9e-17 | 2e-16 |
| CRAG | 200 | 30.5 | 64.5 | +34.0 [+25.0, +42.5] | 84 / 16 | 2.6e-12 | 2.6e-12 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 61.5 | 64.5 | +3.0 [-2.5, +8.5] | 13 | 19 | 0.38 |
| old \|E\| > k | 21 | 76.2 | 81.0 | +4.8 [-9.5, +19.0] | 1 | 2 | 1 |
| old \|E\| <= k | 179 | 59.8 | 62.6 | +2.8 [-2.8, +8.9] | 12 | 17 | 0.46 |

## Paired comparison vs `pilot_2wiki_4o-mini_k1_L5.jsonl` (ablation: none)
| n | this run | compare run | diff (pp) [95% CI] | this-only / compare-only correct | McNemar p |
|---|---|---|---|---|---|
| 200 | 64.5 | 66.0 | -1.5 [-6.0, +3.0] | 9 / 12 | 0.66 |
Compare run: mean tokens 16016, mean \|E\| 1.00, mean loops 2.77.

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 22517 (22029 in / 488 out) | 0.0036 | 20.4 | 13.1 |
| SEAL (old, released) | 15443 | 0.0024 | 17.9 | n/a |
| Basic RAG (released) | 293 | 0.0000 | 1.8 | n/a |
| Self-RAG (released) | 2037 | 0.0003 | 7.7 | n/a |
| CRAG (released) | 774 | 0.0001 | 5.3 | n/a |

Total spend for this run: $1.0756 (judge $0.3562).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **70.6%**; questions with any such entity: **156/200 (78.0%)**.
Ledger source: 172 rows from ranker-selected entities, 28 from all cached entities. Mean ledger size 1.6; mean pool size 2.60; mean repair loops 5.00.

## Errors / invalid judge outputs
None.
