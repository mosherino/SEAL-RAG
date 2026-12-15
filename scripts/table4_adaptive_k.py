"""Table 4 (R1.6): SEAL (fixed, k=5) vs Adaptive-k (buffer / no buffer) on 2WikiMultiHopQA, 200 questions.

Paired on the same question IDs. Exact McNemar; Holm across the two Adaptive-k variants per model.
Raw and adjusted p-values; 95% paired bootstrap CIs (10,000 resamples, seed 20250101).
Evidence metrics are recomputed with the same rules for every method (scripts/common.py).
No API calls.
"""
import json
import sys
from pathlib import Path

from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RELEASED, REPO, evidence_metrics, experiments, parse_inputs, passage_title, read_csv, to_bool  # noqa: E402
from evaluate import boot_ci, paired  # noqa: E402

R = REPO / "results" / "rerun_evidence_cap"
CONFIGS = [  # model, Adaptive-k file, fixed SEAL rerun (2Wiki, k=5, L=5)
    ("gpt-4o-mini", "seal_rag_4o_mini.csv", "k5_replace_2wiki_4o-mini_L5.jsonl"),
    ("gpt-4o", "seal_rag_4o.csv", "2wiki_4o_k5_L5.jsonl"),
]


def main():
    L = ["# Table 4: SEAL-RAG (fixed) vs Adaptive-k, 2WikiMultiHopQA (N = 200), k = 5", "",
         "Exact McNemar on paired questions; Holm correction across the two Adaptive-k variants within each model. "
         "Evidence metrics recomputed identically for all methods (set precision = hits/|E|; recall = hits/|gold|).", ""]
    for model, afile, seal_file in CONFIGS:
        rows = read_csv(RELEASED / "experiment_comparison/2WikiMultihopQA/adaptive_k_vs_seal_rag" / afile)
        seal = {json.loads(l)["id"]: json.loads(l) for l in (R / seal_file).read_text().splitlines()}
        seal_ok = {i: r for i, r in seal.items() if r.get("error") is None}
        L += [f"## {model}", "",
              "| Method | Judge-EM [95% CI] | Set precision | Recall | mean \\|E\\| | SEAL − method (pp) [95% CI] | p raw | p Holm |",
              "|---|---|---|---|---|---|---|---|"]
        s_acc = [bool(r["judge_score"]) for r in seal_ok.values()]
        s_ev = [evidence_metrics(r["evidence_titles"], r["gold_titles"], 5) for r in seal_ok.values()]
        lo, hi = boot_ci(s_acc)
        seal_line = (f"| **SEAL-RAG (fixed)** | **{100 * sum(s_acc) / len(s_acc):.1f}** [{100 * lo:.1f}, {100 * hi:.1f}] | "
                     f"{100 * sum(e['set_precision'] for e in s_ev) / len(s_ev):.1f} | "
                     f"{100 * sum(e['recall'] for e in s_ev) / len(s_ev):.1f} | "
                     f"{sum(r['evidence_size'] for r in seal_ok.values()) / len(seal_ok):.2f} | — | — | — |")
        tests = []
        for exp in [e for e in experiments(rows[0]) if e.startswith("adaptive")]:
            name = "Adaptive-k (Buffer)" if "with_buffer" in exp else "Adaptive-k (No Buffer)"
            corr, ev, sizes = {}, [], []
            for r in rows:
                q = parse_inputs(r)
                corr[q["id"]] = to_bool(r.get(f"{exp}_final_answer_correct"))
                docs = (json.loads(r[f"{exp}_outputs"]) or {}).get("docs_to_use") or []
                titles = [passage_title(d, q["gold_titles"]) for d in docs]
                ev.append(evidence_metrics(titles, q["gold_titles"], 5))
                sizes.append(len(docs))
            st = paired({i: bool(r["judge_score"]) for i, r in seal_ok.items()}, corr)
            vals = [v for v in corr.values() if v is not None]
            blo, bhi = boot_ci(vals)
            tests.append((name, st, vals, ev, sizes, blo, bhi))
        _, padj, _, _ = multipletests([t[1]["p"] for t in tests], method="holm")
        for (name, st, vals, ev, sizes, blo, bhi), pa in zip(tests, padj):
            L.append(f"| {name} | {100 * sum(vals) / len(vals):.1f} [{100 * blo:.1f}, {100 * bhi:.1f}] | "
                     f"{100 * sum(e['set_precision'] for e in ev) / len(ev):.1f} | {100 * sum(e['recall'] for e in ev) / len(ev):.1f} | "
                     f"{sum(sizes) / len(sizes):.2f} | {st['diff']:+.1f} [{st['ci'][0]:+.1f}, {st['ci'][1]:+.1f}] | "
                     f"{st['p']:.2g} | {pa:.2g} |")
        L += [seal_line, ""]
    out = R / "TABLE4_ADAPTIVE_K.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
