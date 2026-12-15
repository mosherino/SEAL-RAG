"""Shared helpers for the evidence-cap audit / rerun / evaluation scripts.

Title handling (used everywhere):
  - Each indexed passage is "<title>: <sentences>" (see indexing notebooks).
  - A passage matches a gold title if its text starts with "<gold title>:".
  - Otherwise its title is text.split(":", 1)[0] (same as experiment.ipynb).
  - Titles are normalised with strip() + casefold() before set operations,
    and the evidence set is deduplicated by normalised title.
"""
import ast
import csv
import os

os.environ["LANGCHAIN_TRACING_V2"] = "false"   # results are logged locally; no LangSmith tracing
os.environ["LANGSMITH_TRACING"] = "false"
import json
import re
import sys
from pathlib import Path

csv.field_size_limit(sys.maxsize)

REPO = Path(__file__).resolve().parents[1]
RELEASED = REPO / "src" / "files"

# Released CSV per (dataset, model, k) for SEAL main-table configs.
RELEASED_CSV = {
    ("2wiki", "gpt-4o-mini", 1): "experiment_comparison/2WikiMultihopQA/seal_rag_k_1_model_4o_mini.csv",
    ("2wiki", "gpt-4o", 1): "experiment_comparison/2WikiMultihopQA/seal_rag_k_1_model_4o.csv",
    ("2wiki", "gpt-4o-mini", 3): "experiment_comparison/2WikiMultihopQA/seal_rag_k_3_model_4o_mini.csv",
    ("2wiki", "gpt-4o", 3): "experiment_comparison/2WikiMultihopQA/seal_rag_k_3_model_4o.csv",
    ("2wiki", "gpt-4o-mini", 5): "experiment_comparison/2WikiMultihopQA/seal_rag_k_5_model_4o_mini.csv",
    ("2wiki", "gpt-4o", 5): "experiment_comparison/2WikiMultihopQA/seal_rag_k_5_model_4o.csv",
    ("hotpotqa", "gpt-4o", 1): "experiment_comparison/k_1/seal_k_1_model_4_o.csv",
    ("hotpotqa", "gpt-4o", 3): "experiment_comparison/k_3/seal_k_3_model_4_o.csv",
}

PINECONE_INDEX = {"2wiki": "seal-2wiki-v1", "hotpotqa": "seal-v3-hard"}


def norm(title: str) -> str:
    return (title or "").strip().casefold()


def read_csv(path):
    """Read a CSV; if only a gzip-compressed copy (<path>.gz) exists, read that (large files are stored compressed)."""
    path = Path(path)
    if not path.exists() and Path(str(path) + ".gz").exists():
        import gzip
        with gzip.open(str(path) + ".gz", "rt", newline="") as f:
            return list(csv.DictReader(f))
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def experiments(row: dict) -> list:
    """Experiment (method column) prefixes present in a released CSV row."""
    return [c[: -len("_outputs")] for c in row if c.endswith("_outputs") and c != "reference_outputs"]


def method_of(exp: str) -> str:
    for m in ("seal", "basic", "crag", "self", "adaptive"):
        if exp.startswith(m):
            return m
    return exp.split("_")[0]


def k_of(exp: str):
    m = re.search(r"_k_(\d+)_", exp)
    return int(m.group(1)) if m else None


def parse_inputs(row: dict) -> dict:
    inp = json.loads(row["inputs"])
    sf = inp.get("supporting_facts")
    if isinstance(sf, str):
        sf = ast.literal_eval(sf)
    gold = list(dict.fromkeys(sf["title"]))  # ordered, deduplicated
    ref = json.loads(row["reference_outputs"]) if row.get("reference_outputs") else {}
    return {
        "id": row["id"],
        "question": inp["question"],
        "gold_titles": gold,
        "gold_answer": ref.get("answer"),
    }


def passage_title(text: str, gold_titles=()) -> str:
    """Title of a passage string; prefers an exact '<gold>:' prefix match."""
    text = text or ""
    for g in gold_titles:
        if text.startswith(f"{g}:"):
            return g
    return text.split(":", 1)[0].strip()


def evidence_metrics(evidence_titles, gold_titles, k):
    """Set precision (÷|E|), P@k (÷k), recall, F1 over deduplicated normalised titles."""
    E = list(dict.fromkeys(norm(t) for t in evidence_titles if t))
    G = {norm(g) for g in gold_titles}
    hits = len(set(E) & G)
    set_p = hits / len(E) if E else 0.0
    p_at_k = hits / k
    rec = hits / len(G) if G else 0.0
    f1 = 2 * set_p * rec / (set_p + rec) if (set_p + rec) else 0.0
    return {"E_raw": len(evidence_titles), "E_dedup": len(E), "hits": hits, "set_precision": set_p, "p_at_k": p_at_k, "recall": rec, "f1": f1}


def to_bool(v):
    s = str(v).strip().lower()
    if s in ("true", "1", "1.0"):
        return True
    if s in ("false", "0", "0.0"):
        return False
    return None


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None
