# SEAL-RAG

**Replace, Don't Expand: Mitigating Context Dilution in Multi-Hop RAG via Fixed-Budget Evidence Assembly**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.3+-green.svg)](https://github.com/langchain-ai/langgraph)

> 📄 [Paper (arXiv)](https://arxiv.org/abs/2512.10787) | [HuggingFace Papers](https://huggingface.co/papers/2512.10787)

---

![SEAL-RAG Architecture](src/files/assets/seal_rag_architecture.png)

## Overview

SEAL-RAG is a training-free controller for Retrieval-Augmented Generation on multi-hop questions. Instead of adding more retrieved passages to the context, it **repairs** the evidence: it finds what is missing, retrieves it with targeted micro-queries, and **replaces** low-utility passages, so the answer generator never receives more than **k** passages.

### Key Features
- 🔄 **Search → Extract → Assess → Loop:** a repair cycle with a loop budget L (default 5).
- 🎯 **Entity-anchored repair:** on-the-fly extraction of entities and relations, and micro-queries for the missing ones.
- ⚖️ **Fixed-budget replacement:** an LLM ranker keeps at most k passages from the candidate pool; the generator receives these passages and the entity ledger.
- 📊 **Reproducible benchmarks:** HotpotQA (distractor setting, first 1,000 validation questions) and 2WikiMultiHopQA (first 200 validation questions), with all outputs and analysis scripts.
- 🛠️ **Stack:** LangGraph, Pinecone, OpenAI.

---

## Revision (v2.0-revision)

The revised version of the paper uses the code at tag [`v2.0-revision`](https://github.com/mosherino/SEAL-RAG/tree/v2.0-revision). Changes from the first release:

- **Passage limit enforced.** The ranker now returns at most k passages (most useful first), and the generator receives a hard top-k (`src/modules/agents/rank_evidence.py`, `src/modules/agents/generate_answer.py`; tests in `tests/test_evidence_cap.py`). In the first release, the generator could receive more than k passages.
- **All affected results were rerun** with the corrected code. Every output record stores the commit hash, the settings and the evidence kept at each step.
- **New experiments:** component ablations, replace vs. append with identical micro-queries, a controlled distractor test, cost per question, and a reranking baseline.
- **Defaults match the paper:** loop budget L = 5, temperature 0, triplet extraction temperature 0.2.

**[RESULTS.md](RESULTS.md)** maps every table of the revised paper to its output files and to the script that recomputes it, including raw and Holm-adjusted p-values.

---

## Quick Start

**Prerequisites:**
- Python 3.11+
- OpenAI API key
- Pinecone API key
- Tavily API key (only for the CRAG baseline)

### 1. Install dependencies

```bash
uv python install 3.11
uv sync --extra dev            # add --extra ollama for the local gemma3:4b answer model
```

### 2. Set up environment

```bash
cp env.example .env
# Edit .env and add your API keys:
# OPENAI_API_KEY=...
# PINECONE_API_KEY=...
# TAVILY_API_KEY=...   (CRAG only)
```

### 3. Data & indexing

The evaluation sets are the first 1,000 questions of the HotpotQA validation split (distractor setting) and the first 200 questions of the 2WikiMultiHopQA validation split. Their identifiers are listed in [`data/question_ids/`](data/question_ids/).

Build the Pinecone indexes from the context passages provided with these questions:

| Notebook | Dataset | Index | Passages |
| :--- | :--- | :--- | :--- |
| `indexing.ipynb` | HotpotQA (first 1,000) | `seal-v3-hard` | 9,927 |
| `indexing_wiki_2.ipynb` | 2WikiMultiHopQA (first 200) | `seal-2wiki-v1` | 1,585 (repeated passages removed) |

```bash
uv run jupyter notebook indexing.ipynb
```

### 4. Run the graph

**Option A: Interactive UI (LangGraph Studio)**

```bash
uv run langgraph dev
# Open http://localhost:2024 in your browser
```

**Option B: Python API**

```python
import asyncio
from src.workflow_manager import build_seal_rag_graph

graph = build_seal_rag_graph()
config = {"configurable": {
    "model": "openai:gpt-4o-mini",
    "retriever_k": 3,                       # k: passages per retrieval and evidence budget
    "repair_loop_limit": 5,                 # L: loop budget
    "pinecone_index_name": "seal-v3-hard",  # HotpotQA index
}}
result = asyncio.run(graph.ainvoke(
    {"user_query": "Which city hosted the Olympic Games in the same year that the band Blur released the album Parklife?"},
    config=config,
))
print(result["final_answer"])
```

---

## Configuration

The graph parameters are set at runtime via `configurable`:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `model` | `openai:gpt-4o` | LLM for the controller and the generator (gpt-4o, gpt-4o-mini, gpt-4.1, gpt-4.1-mini) |
| `retriever_k` | `5` | k: passages returned by each retrieval call, and the maximum number of passages passed to the generator (\|E\| ≤ k) |
| `repair_loop_limit` | `5` | L: maximum number of repair iterations |
| `temperature` | `0.0` | Temperature of all model calls except extraction |
| `extraction_temperature` | `0.2` | Temperature of triplet extraction |
| `pinecone_index_name` | `seal-2wiki-v1` | `seal-v3-hard` (HotpotQA) or `seal-2wiki-v1` (2WikiMultiHopQA) |
| `ablation_no_ledger`, `ablation_append_pool`, `ablation_no_gate` | `False` | Ablation switches used in the paper (off = SEAL-RAG) |
| `generator_model` | `None` | Separate answer model (e.g. `ollama:gemma3:4b`); `None` = same as `model` |

**Full configuration reference:** [`src/modules/configuration.py`](src/modules/configuration.py)

---

## Experiments & Reproduction

| What | Where |
| :--- | :--- |
| Map of paper tables → output files → scripts | [RESULTS.md](RESULTS.md) |
| Revision runs (SEAL-RAG with the passage limit, new experiments) | `scripts/rerun_seal.py` and the other scripts in `scripts/` (usage at the top of each file) |
| Analysis of the outputs (no API calls) | `scripts/paper_tables.py`, `scripts/evaluate.py`, `scripts/evidence_ttests.py`, `scripts/table4_adaptive_k.py`, `scripts/analyze_paired_append.py`, `scripts/analyze_distractor.py` |
| Original runs (first release) | `experiment.ipynb` (runs), `statistical_confidence.ipynb` (statistics) |
| Tests | `uv run pytest` |

---

## Results Data

| Folder | Content |
| :--- | :--- |
| `results/rerun_evidence_cap/` | Revision outputs (one JSON record per question), per-run reports, p-value files |
| `results/rerun_evidence_cap/thesis_wide/` | Original HotpotQA runs of gpt-4o-mini, gpt-4.1 and gpt-4.1-mini (gzip-compressed CSV) |
| `src/files/experiment_comparison/` | Original runs: HotpotQA (gpt-4o, k = 1 and k = 3) and 2WikiMultiHopQA (k = 1, 3, 5; Adaptive-k) |
| `src/files/ablations/` | Original loop-budget ablations (HotpotQA, k = 1) |
| `data/question_ids/` | Question identifiers of both evaluation sets |

---

## Project Structure

```
.
├── src/
│   ├── files/              # Original-run outputs & assets
│   ├── modules/            # Core logic (retrieval, extraction, assessment, micro-queries, ranking, answer)
│   ├── other_rags/         # Baselines (Basic RAG, Self-RAG, CRAG, Adaptive-k)
│   └── workflow_manager.py # LangGraph construction
├── scripts/                # Revision runs and analysis scripts
├── results/rerun_evidence_cap/  # Revision outputs and reports
├── data/question_ids/      # Question identifiers of the evaluation sets
├── tests/                  # Tests (passage limit, ablation switches, defaults)
├── RESULTS.md              # Paper table → files → script
├── indexing.ipynb          # HotpotQA index
├── indexing_wiki_2.ipynb   # 2WikiMultiHopQA index
├── experiment.ipynb        # Original evaluation notebook
├── statistical_confidence.ipynb # Original statistical analysis notebook
└── README.md
```

---

## Citation

If you use this code or data in your research, please cite our paper:

```bibtex
@inproceedings{lahmy2026sealrag,
  title     = {Taking RAG Systems to the Next Level: Reasoning That Doesn't Blow Up Your Context},
  author    = {Lahmy, Moshe and Yozevitch, Roi},
  booktitle = {2026 IEEE Swiss Conference on Data Science (SDS)},
  year      = {2026},
  publisher = {IEEE}
}
```

An extended version with additional analyses and full experimental details is available on arXiv:

```bibtex
@article{lahmy2025replace,
  title   = {Replace, Don't Expand: Mitigating Context Dilution in Multi-Hop RAG via Fixed-Budget Evidence Assembly},
  author  = {Lahmy, Moshe and Yozevitch, Roi},
  journal = {arXiv preprint arXiv:2512.10787},
  year    = {2025}
}
```

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
