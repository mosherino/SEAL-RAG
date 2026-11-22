"""Phase 1: audit the released outputs (no API calls).

For every released CSV and every method column:
  |E| from docs_to_use (what the generator saw), mean/max |E|, % rows with |E| > k,
  mean reported precision/recall, recomputed set precision / P@k / recall,
  mean tokens / latency / cost, accuracy, and revision_id from the *_run metadata.

Usage: python scripts/audit_released_outputs.py [--extra path.csv ...] [--out DIR]
"""
import argparse
import json
import re
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (RELEASED, REPO, evidence_metrics, experiments, k_of, method_of,  # noqa: E402
                    parse_inputs, passage_title, read_csv, to_bool, to_float)


def audit_file(path: Path):
    rows = read_csv(path)
    out = []
    for exp in experiments(rows[0]):
        k = k_of(exp)
        sizes, rep_p, rep_r, tok, lat, cost, acc = [], [], [], [], [], [], []
        set_p, p_at_k, rec = [], [], []
        source_field, revs = set(), set()
        for r in rows:
            meta = parse_inputs(r)
            try:
                o = json.loads(r[f"{exp}_outputs"]) or {}
            except (json.JSONDecodeError, TypeError):
                o = {}
            docs = o.get("docs_to_use")
            field = "docs_to_use"
            if not docs:
                docs, field = o.get("retrieved_docs_list") or [], "retrieved_docs_list"
            source_field.add(field)
            sizes.append(len(docs))
            if k:
                titles = [passage_title(d if isinstance(d, str) else str(d), meta["gold_titles"]) for d in docs]
                m = evidence_metrics(titles, meta["gold_titles"], k)
                set_p.append(m["set_precision"]); p_at_k.append(m["p_at_k"]); rec.append(m["recall"])
            for lst, col in ((rep_p, "precision"), (rep_r, "recall"), (tok, "tokens"), (lat, "latency"), (cost, "total_cost")):
                v = to_float(r.get(f"{exp}_{col}"))
                if v is not None:
                    lst.append(v)
            b = to_bool(r.get(f"{exp}_final_answer_correct"))
            if b is not None:
                acc.append(b)
            revs.update(re.findall(r'"revision_id":\s*"([^"]+)"', r.get(f"{exp}_run", "")))
        mean = lambda x: st.mean(x) if x else float("nan")  # noqa: E731
        out.append({
            "file": str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
            "experiment": exp, "method": method_of(exp), "k": k, "n": len(rows),
            "evidence_field": "/".join(sorted(source_field)),
            "mean_E": mean(sizes), "max_E": max(sizes) if sizes else 0,
            "rows_over_k": sum(s > k for s in sizes) if k else None,
            "pct_over_k": 100 * sum(s > k for s in sizes) / len(sizes) if k else None,
            "acc_pct": 100 * sum(acc) / len(rows), "acc_valid": len(acc),
            "reported_precision": 100 * mean(rep_p), "reported_recall": 100 * mean(rep_r),
            "recomputed_set_precision": 100 * mean(set_p), "recomputed_p_at_k": 100 * mean(p_at_k),
            "recomputed_recall": 100 * mean(rec),
            "mean_tokens": mean(tok), "mean_latency_s": mean(lat), "total_cost_usd": sum(cost),
            "revision_id": ",".join(sorted(revs)),
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", nargs="*", default=[], help="additional local result CSVs to audit")
    ap.add_argument("--out", default=str(REPO / "results" / "rerun_evidence_cap" / "audit"))
    a = ap.parse_args()
    files = sorted(RELEASED.glob("experiment_comparison/**/*.csv")) + sorted(RELEASED.glob("ablations/*.csv"))
    files += [Path(p) for p in a.extra]
    rows = [res for f in files for res in audit_file(f)]

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "audit.json").write_text(json.dumps(rows, indent=1))

    def fmt(v, nd=1):
        return "" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))
    hdr = ["file", "experiment", "k", "n", "evidence_field", "mean_E", "max_E", "rows_over_k", "pct_over_k", "acc_pct",
           "reported_precision", "recomputed_set_precision", "recomputed_p_at_k", "reported_recall", "recomputed_recall",
           "mean_tokens", "mean_latency_s", "total_cost_usd", "revision_id"]
    lines = ["# Audit of released outputs", "",
             "|E| = number of passages in `docs_to_use` (falls back to `retrieved_docs_list` when absent), i.e. what the generator saw.",
             "Set precision = hits/|E| (deduplicated, normalised titles); P@k = hits/k. Over-k flag: > 1% of rows with |E| > k.", "",
             "| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    for r in rows:
        r2 = dict(r); r2["file"] = Path(r["file"]).name
        flag = " ⚠" if r["method"] == "seal" and r["pct_over_k"] and r["pct_over_k"] > 1 else ""
        r2["experiment"] = r["experiment"] + flag
        lines.append("| " + " | ".join(fmt(r2[h], 2 if h in ("mean_E", "total_cost_usd") else 1) for h in hdr) + " |")
    (out / "AUDIT.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
