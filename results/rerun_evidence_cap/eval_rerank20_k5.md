# Evaluation: 2wiki / gpt-4o-mini / k=5 / L=None / ablation=none

- Run file: `results/rerun_evidence_cap/rerank20_2wiki_4o-mini_k5.jsonl` (200 rows; commit `5e4bde5`)
- Paired with: `seal_rag_k_5_model_4o_mini.csv` (old SEAL column `seal_rag_200_k_5_model_4o_mini_v2-8080c870`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 200/200 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (Basic RAG, 57.0%) with Holm p < 0.05 | diff +12.5 pp, Holm p = 2.8e-05 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 66.5% -> new 69.5% (+3.0 pp) | report |

## Accuracy (judge)
Capped SEAL: **69.5%** (95% bootstrap CI 63.0–75.5), n valid = 200/200

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 2.35 | 5 | 0 (0.0%) | 0 | 86.8 | 38.6 | 84.0 | 83.7 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 200 | 57.0 | 69.5 | +12.5 [+7.0, +18.0] | 29 / 4 | 1.1e-05 | 2.8e-05 |
| Self-RAG | 200 | 54.5 | 69.5 | +15.0 [+9.0, +21.5] | 38 / 8 | 9.2e-06 | 2.8e-05 |
| CRAG | 200 | 55.0 | 69.5 | +14.5 [+7.0, +22.0] | 45 / 16 | 0.00026 | 0.00026 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 200 | 66.5 | 69.5 | +3.0 [-4.5, +10.5] | 26 | 32 | 0.51 |
| old \|E\| > k | 0 | nan | nan | +nan [+nan, +nan] | 0 | 0 | nan |
| old \|E\| <= k | 200 | 66.5 | 69.5 | +3.0 [-4.5, +10.5] | 26 | 32 | 0.51 |

## Paired comparison vs `k5_replace_2wiki_4o-mini_L5.jsonl` (ablation: none)
| n | this run | compare run | diff (pp) [95% CI] | this-only / compare-only correct | McNemar p |
|---|---|---|---|---|---|
| 200 | 69.5 | 70.5 | -1.0 [-7.5, +5.5] | 21 / 23 | 0.88 |
Compare run: mean tokens 29192, mean \|E\| 2.10, mean loops 2.34.

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 3153 (3136 in / 17 out) | 0.0005 | 2.3 | 2.0 |
| SEAL (old, released) | 28850 | 0.0043 | 18.6 | n/a |
| Basic RAG (released) | 847 | 0.0001 | 1.9 | n/a |
| Self-RAG (released) | 6487 | 0.0010 | 14.9 | n/a |
| CRAG (released) | 2620 | 0.0004 | 7.5 | n/a |

Total spend for this run: $0.4556 (judge $0.3595).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **0.0%**; questions with any such entity: **0/200 (0.0%)**.
Ledger source: 0 rows from ranker-selected entities, 0 from all cached entities. Mean ledger size 0.0; mean pool size 20.00; mean repair loops 0.00.

## Errors / invalid judge outputs
None.
