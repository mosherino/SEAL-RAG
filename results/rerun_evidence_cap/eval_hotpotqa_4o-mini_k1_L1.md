# Evaluation: hotpotqa / gpt-4o-mini / k=1 / L=1 / ablation=none

- Run file: `results/rerun_evidence_cap/hotpotqa_4o-mini_k1_L1.jsonl` (1000 rows; commit `a4cf630`)
- Paired with: `k_1__seal_k_1_model_4_o_mini.csv` (old SEAL column `seal_rag_k_1_model_gpt-4o_mini_v_315-6cc06d2d`)
- Models seen: ['gpt-4o-mini-2024-07-18']; judge: ['gpt-4o-2024-08-06']; judge prompt sha `fa78cbde22f8`

## Pre-registered criteria
| Criterion | Result | Verdict |
|---|---|---|
| 1. Cap: all rows |E| <= k (hard) | 1000/1000 rows; 0 errored rows | PASS |
| 2. Validity: <= 2 errors or invalid judge outputs | 0 errors + 0 invalid | PASS |
| 3. Claim: beats best baseline (CRAG, 54.9%) with Holm p < 0.05 | diff +4.2 pp, Holm p = 0.014 | PASS |
| 4. Change vs old SEAL (report; |diff| <= ~2 pp is noise) | old 62.0% -> new 59.1% (-2.9 pp) | report |

## Accuracy (judge)
Capped SEAL: **59.1%** (95% bootstrap CI 56.0–62.1), n valid = 1000/1000

## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)
| mean \|E\| | max \|E\| | rows \|E\| > k | rows \|E\| = 0 | set precision | P@k | recall | F1 |
|---|---|---|---|---|---|---|---|
| 1.00 | 1 | 0 (0.0%) | 0 | 87.8 | 87.8 | 43.9 | 58.5 |

## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)
| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |
|---|---|---|---|---|---|---|---|
| Basic RAG | 1000 | 41.4 | 59.1 | +17.7 [+14.5, +20.9] | 237 / 60 | 4.8e-26 | 1.5e-25 |
| Self-RAG | 997 | 48.2 | 59.1 | +10.8 [+7.6, +13.9] | 188 / 80 | 3.4e-11 | 6.9e-11 |
| CRAG | 1000 | 54.9 | 59.1 | +4.2 [+0.9, +7.5] | 162 / 120 | 0.014 | 0.014 |

## Old (uncapped) SEAL vs new (capped) SEAL
| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |
|---|---|---|---|---|---|---|---|
| All | 1000 | 62.0 | 59.1 | -2.9 [-4.9, -1.0] | 63 | 34 | 0.0042 |
| old \|E\| > k | 25 | 88.0 | 84.0 | -4.0 [-12.0, +0.0] | 1 | 0 | 1 |
| old \|E\| <= k | 975 | 61.3 | 58.5 | -2.9 [-4.9, -0.9] | 62 | 34 | 0.0056 |

## Cost per query
New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). Released columns are LangSmith's per-trace totals.
| Method | mean tokens | mean $ | mean latency (s) | LLM calls |
|---|---|---|---|---|
| **SEAL (capped, new)** | 8495 (8250 in / 245 out) | 0.0014 | 9.1 | 5.7 |
| SEAL (old, released) | 11342 | 0.0018 | 12.3 | n/a |
| Basic RAG (released) | 268 | 0.0000 | 1.9 | n/a |
| Self-RAG (released) | 1642 | 0.0003 | 10.9 | n/a |
| CRAG (released) | 1267 | 0.0002 | 4.5 | n/a |

Total spend for this run: $3.2046 (judge $1.8203).

## Ledger leakage
Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **59.9%**; questions with any such entity: **627/1000 (62.7%)**.
Ledger source: 848 rows from ranker-selected entities, 152 from all cached entities. Mean ledger size 1.4; mean pool size 1.46; mean repair loops 0.62.

## Errors / invalid judge outputs
None.
