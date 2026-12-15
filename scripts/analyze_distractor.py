"""Analyse the controlled distractor test.

Pre-registered rule: dilution is shown for a reader if accuracy with 16 distractors is lower
than with 0 (exact McNemar, Holm across the 3 readers, p < 0.05).
Also: accuracy curve with 95% bootstrap CIs (10,000 resamples, seed 20250101).
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import boot_ci, paired  # noqa: E402

NS = [0, 2, 4, 8, 16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = [json.loads(l) for l in Path(a.run).read_text().splitlines() if l.strip()]
    readers = list(dict.fromkeys(r["reader"] for r in rows))
    score = defaultdict(dict)   # (reader, N) -> id -> bool|None
    tok = defaultdict(list)
    for r in rows:
        score[(r["reader"], r["n_distractors"])][r["id"]] = r.get("judge_score") if r.get("error") is None else None
        if r.get("reader_prompt_tokens"):
            tok[(r["reader"], r["n_distractors"])].append(r["reader_prompt_tokens"])

    L = ["# Controlled distractor test (2WikiMultiHopQA, 200 questions)", "",
         "Reader sees all gold passages + N hard distractors (top-ranked non-gold passages from `seal-2wiki-v1`), "
         "shuffled with a fixed seed. Basic RAG prompt. Judge: gpt-4o.", "",
         "## Accuracy (%) by number of distractors [95% bootstrap CI]", "",
         "| Reader | " + " | ".join(f"N={n}" for n in NS) + " |", "|---|" + "---|" * len(NS)]
    for m in readers:
        cells = []
        for n in NS:
            v = [bool(x) for x in score[(m, n)].values() if x is not None]
            lo, hi = boot_ci(v) if v else (float("nan"),) * 2
            cells.append(f"{100 * sum(v) / len(v):.1f} [{100 * lo:.1f}, {100 * hi:.1f}]" if v else "n/a")
        L.append(f"| {m} | " + " | ".join(cells) + " |")
    L += ["", "Mean reader prompt tokens: " + "; ".join(
        f"N={n}: {sum(tok[(readers[0], n)]) / max(len(tok[(readers[0], n)]), 1):.0f}" for n in NS), ""]

    tests = [(m, paired(score[(m, 16)], score[(m, 0)])) for m in readers]
    _, padj, _, _ = multipletests([t["p"] for _, t in tests], method="holm")
    L += ["## Pre-registered test: N=16 vs N=0 (exact McNemar, Holm across readers)", "",
          "| Reader | n | acc N=0 | acc N=16 | diff (pp) [95% CI] | lost / gained | p raw | p Holm | Dilution shown? |",
          "|---|---|---|---|---|---|---|---|---|"]
    for (m, t), pa in zip(tests, padj):
        shown = t["diff"] < 0 and pa < 0.05
        L.append(f"| {m} | {t['n']} | {t['acc_b']:.1f} | {t['acc_a']:.1f} | {t['diff']:+.1f} "
                 f"[{t['ci'][0]:+.1f}, {t['ci'][1]:+.1f}] | {t['b_only']} / {t['a_only']} | {t['p']:.2g} | {pa:.2g} | "
                 f"**{'YES' if shown else 'no'}** |")
    errs = [r for r in rows if r.get("error")]
    inval = [r for r in rows if r.get("error") is None and r.get("judge_score") is None]
    cost = sum((r.get("reader_cost_usd") or 0) + (r.get("judge_cost_usd") or 0) for r in rows)
    L += ["", f"Rows: {len(rows)}; errors: {len(errors := errs)}; invalid judge: {len(inval)}; total cost ${cost:.2f}."]
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
