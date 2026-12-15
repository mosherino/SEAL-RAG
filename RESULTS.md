# Results: where each number in the paper comes from

This file maps every table of the revised paper to its output files and to the script that recomputes it.
All analysis scripts read local files only (no API calls). Run them from the repository root after installing
the dependencies (see [README.md](README.md)).

## Two sources of outputs

| Folder | What it holds | Produced by |
| :--- | :--- | :--- |
| `src/files/` | Outputs of the **original runs** (baselines, SEAL-RAG before the passage limit was enforced, Adaptive-k, original ablations) | Code at `main` before the revision (`experiment.ipynb`) |
| `results/rerun_evidence_cap/thesis_wide/` | Original runs of the **other backbones** on HotpotQA (gpt-4o-mini, gpt-4.1, gpt-4.1-mini at k = 1 and k = 3), stored gzip-compressed (`*.csv.gz`; the scripts read them directly) | Same as above |
| `results/rerun_evidence_cap/` | Outputs of the **revision runs**: SEAL-RAG with the passage limit enforced (at most k passages), and all new experiments | This branch (tag `v2.0-revision`) |

Every revision output file has one JSON record per question. Each record stores the commit hash it ran on
(`commit`), the settings (`config`: dataset, model, k, L, index, ablation), the passages passed to the generator
(`evidence_titles`), the candidate pool (`pool_titles`), the micro-queries (`micro_query_history`), a per-step
trace (`trace`: retrieval, extraction, assessment, micro-query, ranking, generation), tokens, LLM calls, latency,
cost, the answer and the judge's verdict. Every SEAL-RAG record passes at most k passages to the generator
(checked on every record; see also `tests/test_evidence_cap.py`). The only exception is the append answer of
Table 7, which passes the whole candidate pool by design.

The evaluation sets are the first 1,000 HotpotQA and the first 200 2WikiMultiHopQA validation questions. Their
identifiers are in `data/question_ids/` (dataset id, the id used in the output files, and the question), written
by `scripts/make_question_ids.py`.

## Paper tables

Paths below are relative to `results/rerun_evidence_cap/` unless they start with `src/`.

| Table | Content | SEAL-RAG rows (revision runs) | Other rows | Recompute with |
| :--- | :--- | :--- | :--- | :--- |
| 1 | HotpotQA, k = 1, four backbones | `hotpotqa_{4o-mini,4o,4.1-mini,4.1}_k1_L5.jsonl` | Original runs: `src/files/experiment_comparison/k_1/seal_k_1_model_4_o.csv` (gpt-4o), `thesis_wide/k_1__*.csv.gz` | `python scripts/paper_tables.py T1` |
| 2 | HotpotQA, k = 3, four backbones | Original runs (not affected: at most 1 of 1,000 questions per model exceeded k; see `audit_thesis/AUDIT.md`) | `src/files/experiment_comparison/k_3/seal_k_3_model_4_o.csv`, `thesis_wide/k_3__*.csv.gz` | `python scripts/paper_tables.py T2` |
| 3 | 2WikiMultiHopQA, k = 1, 3, 5 | k = 1: `pilot_2wiki_4o-mini_k1_L5.jsonl`, `pilotB_2wiki_4o_k1_L5.jsonl`; k = 3: `2wiki_{4o-mini,4o}_k3_L5.jsonl`; k = 5: `k5_replace_2wiki_4o-mini_L5.jsonl`, `2wiki_4o_k5_L5.jsonl` | Original runs: `src/files/experiment_comparison/2WikiMultihopQA/seal_rag_k_*_model_*.csv` | `python scripts/paper_tables.py T3` |
| 4 | SEAL-RAG vs. Adaptive-k (2Wiki, k = 5) | The k = 5 runs of Table 3 | Original runs: `src/files/experiment_comparison/2WikiMultihopQA/adaptive_k_vs_seal_rag/*.csv` | `python scripts/table4_adaptive_k.py` (writes `TABLE4_ADAPTIVE_K.md`), `python scripts/table4_evidence_ttests.py` (output saved in `EVIDENCE_TTESTS_T4.txt`) |
| 5 | Loop budget L (HotpotQA, k = 1) | L = 1: `hotpotqa_{4o-mini,4o,4.1-mini}_k1_L1.jsonl`; L = 5: Table 1 runs | Basic RAG: as in Table 1 | Reports `eval_hotpotqa_*_k1_L1.md`, `eval_hotpotqa_*_k1_L5.md` |
| 6 | Component ablations (gpt-4o-mini, k = 1) | `hotpotqa_4o-mini_k1_L0_noledger.jsonl`, `hotpotqa_4o-mini_k1_L5_noledger.jsonl`, `2wiki_4o-mini_k1_L0{,_noledger}.jsonl`, `abl_no_ledger_2wiki_4o-mini_k1_L5.jsonl`, `abl_no_gate_2wiki_4o-mini_k1_L5.jsonl`, `control_basic_seal_prompt_hotpotqa_*_k1.jsonl` | HotpotQA L = 0 with ledger: original run in `src/files/ablations/Seal-RAG-Ablations - k_1_model_4_o_mini.csv` | `python scripts/paper_tables.py T6` |
| 7 | Replace vs. append, identical micro-queries | `paired_k1_2wiki_4o-mini_L5.jsonl`, `paired_k5_2wiki_4o-mini_L5.jsonl`, `paired_k5w_2wiki_4o-mini+gemma_L5.jsonl` | — | `python scripts/analyze_paired_append.py` (writes `PAIRED_APPEND_RESULTS.md`); pre-registration: `PAIRED_APPEND_PREREG.md` |
| 8 | Controlled distractor test | `distractor_2wiki.jsonl` (passages: `distractor_passages_2wiki.json`) | — | `python scripts/analyze_distractor.py --run results/rerun_evidence_cap/distractor_2wiki.jsonl --out results/rerun_evidence_cap/DISTRACTOR_REPORT.md` |
| 9 | Cost per question (HotpotQA, k = 1) | `hotpotqa_4o_k1_L1.jsonl`, `hotpotqa_4o_k1_L5.jsonl`, `hotpotqa_4o-mini_k1_L5.jsonl`; latency of L = 5: `latency_hotpotqa_4o_k1_L5_200q.jsonl` | `cost_{basic_rag,crag,self_rag}_hotpotqa_4o_k1.jsonl` (baselines re-measured with the same counter) | `python scripts/paper_tables.py T9` |
| 10 | Reranking baseline (2Wiki, gpt-4o-mini) | The k = 1 and k = 5 runs of Table 3 | `rerank20_2wiki_4o-mini_k{1,5}.jsonl` | `python scripts/paper_tables.py T10` |

The printed output of `scripts/paper_tables.py` for Tables 1, 2, 3, 6, 9 and 10 is saved in `PAPER_TABLES.txt`.

## Statistics and p-values

Raw and Holm-adjusted p-values for every comparison in the paper:

| Comparison | File |
| :--- | :--- |
| Judge-EM, SEAL-RAG vs. each baseline (exact McNemar, paired bootstrap 95% CI, Holm within model, dataset and k) | `eval_*.md` (one report per run), Table 2: `PAPER_TABLES.txt` |
| Set precision and recall, SEAL-RAG vs. each baseline (paired two-sided t-tests, Holm) | `EVIDENCE_TTESTS_T1-T3.txt` / `.json` (`python scripts/evidence_ttests.py OUT.json`), `EVIDENCE_TTESTS_T4.txt` |
| Adaptive-k | `TABLE4_ADAPTIVE_K.md`, `EVIDENCE_TTESTS_T4.txt` |
| Replace vs. append | `PAIRED_APPEND_RESULTS.md` |
| Distractor test (Holm across readers) | `DISTRACTOR_REPORT.md` |
| Ablations, cost table and reranking baseline | `PAPER_TABLES.txt` |

Bootstrap: 10,000 resamples, seed 20250101. Title rules for evidence metrics (`scripts/common.py`): titles are
trimmed and lower-cased, repeated titles are counted once, and an empty evidence set has precision 0.
|E| is the number of passages passed to the generator.

## Notes on file names and reports

- `pilot_*` files are the full 200-question runs used in Table 3 (k = 1); they were the first runs after the fix.
- `k5_replace_2wiki_4o-mini_L5.jsonl` is the gpt-4o-mini, k = 5 run used in Tables 3, 4 and 10.
- Each `eval_*.md` report is written by `scripts/evaluate.py`. It checks the run (every record passes at most k
  passages; no errors), compares it with the baselines of the same setting, and compares it with the original
  SEAL-RAG run. In `eval_control_basic_seal_prompt*.md`, the column labelled "SEAL" is the control run
  (Basic RAG's passage answered with SEAL-RAG's answer prompt).
- `audit/` and `audit_thesis/` list, for every original run, how many questions passed more than k passages to
  the generator (`scripts/audit_released_outputs.py`).
- `env.txt` lists the package versions used for the revision runs.

## Re-running experiments (uses the APIs)

The revision runs were produced with `scripts/rerun_seal.py` (SEAL-RAG), `scripts/basic_rag_seal_prompt.py`
(prompt control), `scripts/measure_basic_rag.py` and `scripts/measure_baseline.py` (cost of the baselines),
`scripts/rerank_baseline.py` (reranking baseline) and `scripts/distractor_test.py` (distractor test). Each
script documents its usage at the top. Example (Table 1, gpt-4o-mini):

```bash
python scripts/rerun_seal.py --dataset hotpotqa --model gpt-4o-mini --k 1 --loop-budget 5 \
    --questions-csv results/rerun_evidence_cap/thesis_wide/k_1__seal_k_1_model_4_o_mini.csv \
    --out results/rerun_evidence_cap/my_run.jsonl --cost-cap 5
python scripts/evaluate.py --run results/rerun_evidence_cap/my_run.jsonl --dataset hotpotqa --model gpt-4o-mini --k 1 \
    --released-csv results/rerun_evidence_cap/thesis_wide/k_1__seal_k_1_model_4_o_mini.csv \
    --out results/rerun_evidence_cap/eval_my_run.md
```

LLM outputs vary slightly between runs (triplet extraction uses temperature 0.2), so a new run can differ from
the published one by a few questions.
