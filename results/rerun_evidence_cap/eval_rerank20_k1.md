# Evaluation: 2wiki / gpt-4o-mini / k=1 / L=None / ablation=none

- Run file: `results/rerun_evidence_cap/rerank20_2wiki_4o-mini_k1.jsonl` (200 rows; commit `5e4bde5`)
- Paired with: `seal_rag_k_1_model_4o_mini.csv` (old SEAL column `seal_rag_200_k_1_model_4o_mini_v2-7489ec26`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 30.5%) with Holm p < 0.05 | diff +14.0 pp, Holm p = 0.00076 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 61.5% -> new 44.5% (-17.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **44.5%** (95% bootstrap CI 37.5–51.5), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 94.0 | 94.0 | 42.8 | 58.1 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 18.5 | 44.5 | +26.0 [+20.0, +32.0] | 52 / 0 | 4.4e-16 | 1.3e-15 |
| Self-RAG | 200 | 25.5 | 44.5 | +19.0 [+12.0, +26.0] | 49 / 11 | 7.6e-07 | 1.5e-06 |
| CRAG | 200 | 30.5 | 44.5 | +14.0 [+6.5, +21.5] | 47 / 19 | 0.00076 | 0.00076 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 61.5 | 44.5 | -17.0 [-25.5, -8.0] | 58 | 24 | 0.00022 |
| old \|E\| > k | 21 | 76.2 | 28.6 | -47.6 [-71.4, -23.8] | 11 | 1 | 0.0063 |
| old \|E\| <= k | 179 | 59.8 | 46.4 | -13.4 [-22.3, -4.5] | 47 | 23 | 0.0056 |

## Paired comparison vs `pilot_2wiki_4o-mini_k1_L5.jsonl` (ablation: none)
| n | this run | compare run | diff (pp) [95% CI] | this-only / compare-only correct | McNemar p |
|---|---|---|---|---|---|
| 200 | 44.5 | 66.0 | -21.5 [-30.0, -13.0] | 23 / 66 | 5.7e-06 |
Compare run: mean tokens 16016, mean \|E\| 1.00, mean loops 2.77.

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 2950 (2936 in / 14 out) | 0.0004 | 2.3 | 2.0 |
| SEAL (old, released) | 15443 | 0.0024 | 17.9 | n/a |
| Basic RAG (released) | 293 | 0.0000 | 1.8 | n/a |
| Self-RAG (released) | 2037 | 0.0003 | 7.7 | n/a |
| CRAG (released) | 774 | 0.0001 | 5.3 | n/a |

Total spend for this run: $0.4540 (judge $0.3643).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **0.0%**; questions with any such entity: **0/200 (0.0%)**.
Ledger source: 0 rows from ranker-selected entities, 0 from all cached entities. Mean ledger size 0.0; mean pool size 20.00; mean repair loops 0.00.

## Errors / invalid judge outputs
None.
