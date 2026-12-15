# Evaluation: 2wiki / gpt-4o-mini / k=5 / L=5 / ablation=none

- Run file: `results/rerun_evidence_cap/k5_replace_2wiki_4o-mini_L5.jsonl` (200 rows; commit `ce9807c`)
- Paired with: `seal_rag_k_5_model_4o_mini.csv` (old SEAL column `seal_rag_200_k_5_model_4o_mini_v2-8080c870`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (Basic RAG, 57.0%) with Holm p < 0.05 | diff +13.5 pp, Holm p = 0.0004 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 66.5% -> new 70.5% (+4.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **70.5%** (95% bootstrap CI 64.0–76.5), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 2.10 | 4 | 0 (0.0%) | 0 | 94.9 | 39.7 | 85.0 | 88.1 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 57.0 | 70.5 | +13.5 [+7.0, +20.0] | 39 / 12 | 0.0002 | 0.0004 |
| Self-RAG | 200 | 54.5 | 70.5 | +16.0 [+9.0, +23.0] | 44 / 12 | 2.1e-05 | 6.3e-05 |
| CRAG | 200 | 55.0 | 70.5 | +15.5 [+8.0, +23.5] | 50 / 19 | 0.00024 | 0.0004 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 66.5 | 70.5 | +4.0 [-1.5, +9.5] | 13 | 21 | 0.23 |
| old \|E\| > k | 0 | nan | nan | +nan [+nan, +nan] | 0 | 0 | nan |
| old \|E\| <= k | 200 | 66.5 | 70.5 | +4.0 [-1.5, +9.5] | 13 | 21 | 0.23 |

## Paired comparison vs `k5_append_2wiki_4o-mini_L5.jsonl` (ablation: append_pool)
| n | this run | compare run | diff (pp) [95% CI] | this-only / compare-only correct | McNemar p |
|---|---|---|---|---|---|
| 200 | 70.5 | 68.0 | +2.5 [-2.5, +7.5] | 15 / 10 | 0.42 |
Compare run: mean tokens 30874, mean \|E\| 8.63, mean loops 2.44.

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 29192 (28694 in / 498 out) | 0.0046 | 14.8 | 15.4 |
| SEAL (old, released) | 28850 | 0.0043 | 18.6 | n/a |
| Basic RAG (released) | 847 | 0.0001 | 1.9 | n/a |
| Self-RAG (released) | 6487 | 0.0010 | 14.9 | n/a |
| CRAG (released) | 2620 | 0.0004 | 7.5 | n/a |

Total spend for this run: $1.2770 (judge $0.3564).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **68.2%**; questions with any such entity: **160/200 (80.0%)**.
Ledger source: 187 rows from ranker-selected entities, 13 from all cached entities. Mean ledger size 1.8; mean pool size 8.55; mean repair loops 2.34.

## Errors / invalid judge outputs
None.
