"""Write the question identifiers of both evaluation sets (no API calls).

The evaluation sets are the first N questions of each validation split, loaded exactly as in the
indexing notebooks:
  HotpotQA:        load_dataset("hotpot_qa", "distractor", split="validation[:1000]")   (indexing.ipynb)
  2WikiMultiHopQA: load_dataset("framolfese/2WikiMultihopQA", split="validation[:200]")  (indexing_wiki_2.ipynb)

Each output row gives the position in the validation split, the dataset's own question id, the id used
in the result files of this repository (`run_id`, from the released CSVs in src/files), and the question.
The script checks that every released question is among the first N, with no duplicates.

Usage (either source):
  python scripts/make_question_ids.py                       # uses the `datasets` library
  python scripts/make_question_ids.py --hotpot-arrow PATH --wiki-arrow PATH   # cached .arrow files
"""
import argparse
import csv
import json
import sys
from pathlib import Path

csv.field_size_limit(sys.maxsize)
REPO = Path(__file__).resolve().parents[1]
EC = REPO / "src" / "files" / "experiment_comparison"
OUT = REPO / "data" / "question_ids"

SETS = {
    "hotpotqa": dict(n=1000, hf=("hotpot_qa", "distractor"), released=EC / "k_1" / "seal_k_1_model_4_o.csv",
                     out="hotpotqa_validation_first1000.csv"),
    "2wiki": dict(n=200, hf=("framolfese/2WikiMultihopQA", None), released=EC / "2WikiMultihopQA" / "seal_rag_k_1_model_4o.csv",
                  out="2wikimultihopqa_validation_first200.csv"),
}


def load_split(name, arrow_path):
    """Return (ids, questions) of the full validation split."""
    if arrow_path:
        import pyarrow.ipc as ipc
        try:
            table = ipc.open_stream(arrow_path).read_all()
        except Exception:
            table = ipc.open_file(arrow_path).read_all()
        return table.column("id").to_pylist(), table.column("question").to_pylist()
    from datasets import load_dataset
    path, config = SETS[name]["hf"]
    ds = load_dataset(path, config, split="validation") if config else load_dataset(path, split="validation")
    return list(ds["id"]), list(ds["question"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hotpot-arrow", default=None)
    ap.add_argument("--wiki-arrow", default=None)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, arrow in (("hotpotqa", a.hotpot_arrow), ("2wiki", a.wiki_arrow)):
        cfg = SETS[name]
        ids, questions = load_split(name, arrow)
        ids, questions = ids[: cfg["n"]], questions[: cfg["n"]]
        assert len(set(questions)) == cfg["n"], f"{name}: duplicate questions in the first {cfg['n']}"
        position = {q: i for i, q in enumerate(questions)}
        with open(cfg["released"], newline="") as f:
            released = {json.loads(r["inputs"])["question"]: r["id"] for r in csv.DictReader(f)}
        missing = [q for q in released if q not in position]
        assert not missing and len(released) == cfg["n"], f"{name}: {len(missing)} released questions not in the first {cfg['n']}"
        with open(OUT / cfg["out"], "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["position", "dataset_id", "run_id", "question"])
            for i, (qid, q) in enumerate(zip(ids, questions)):
                w.writerow([i, qid, released[q], q])
        print(f"{name}: {cfg['n']} questions -> {OUT / cfg['out']} (all released questions matched)")


if __name__ == "__main__":
    main()
