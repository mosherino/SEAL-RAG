"""Paired replace vs append from ONE SEAL run per question (identical micro-queries). No API calls.

Per run: accuracy of both answers, replace − append [95% paired bootstrap CI], exact McNemar p,
passages to the generator (mean / max), "I don't know" answers, set precision and recall, and cost.
Pre-registration: results/rerun_evidence_cap/PAIRED_APPEND_PREREG.md
"""
import json
import re
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import REPO, evidence_metrics  # noqa: E402
from evaluate import paired  # noqa: E402

R = REPO / "results" / "rerun_evidence_cap"
RUNS = [
    ("k=1 · answer step gpt-4o-mini", "paired_k1_2wiki_4o-mini_L5.jsonl", 1),
    ("k=5 · answer step gpt-4o-mini", "paired_k5_2wiki_4o-mini_L5.jsonl", 5),
    ("k=5 · answer step gemma3:4b", "paired_k5w_2wiki_4o-mini+gemma_L5.jsonl", 5),
]
ABSTAIN = re.compile(r"\b(don't|do not) know\b|\bunknown\b", re.I)


def abstains(text):
    return bool(ABSTAIN.search((text or "").replace("’", "'")))


def main():
    L = ["# Paired replace vs append (one SEAL run, two answers) — 2WikiMultiHopQA, 200 questions, L = 5", "",
         "Controller gpt-4o-mini; the append answer is generated from the same final state as the replace answer, "
         "so retrieval, micro-queries, ledger and repair reasoning are identical. Exact McNemar; paired bootstrap "
         "95% CI (10,000 resamples, seed 20250101). Primary test (pre-registered): gemma3:4b row, replace wins if p < 0.05.", "",
         "| Setting | n | Replace | Append | Replace − Append [95% CI] | replace-only / append-only correct | p | "
         "passages replace (mean/max) | passages append (mean/max) | set precision R / A | recall R / A | "
         "\"I don't know\" R / A | run $ |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, f, k in RUNS:
        path = R / f
        if not path.exists():
            L.append(f"| {name} | (missing) |")
            continue
        rows = {}
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if r.get("error") is None and "append" in r:
                rows[r["id"]] = r
        ok = [r for r in rows.values() if r.get("judge_score") is not None and r["append"].get("judge_score") is not None]
        rep = {r["id"]: bool(r["judge_score"]) for r in ok}
        app = {r["id"]: bool(r["append"]["judge_score"]) for r in ok}
        s = paired(rep, app)
        a_only = sum(rep[i] and not app[i] for i in rep)
        b_only = sum(app[i] and not rep[i] for i in rep)
        er = [evidence_metrics(r["evidence_titles"], r["gold_titles"], k) for r in ok]
        ea = [evidence_metrics(r["append"]["evidence_titles"], r["gold_titles"], k) for r in ok]
        sr = [r["evidence_size"] for r in ok]
        sa = [r["append"]["evidence_size"] for r in ok]
        cost = sum((r.get("cost_usd") or 0) + (r.get("judge_cost_usd") or 0) + (r.get("append_cost_usd") or 0)
                   + (r.get("failed_attempt_cost_usd") or 0) for r in rows.values())
        errors = sum(1 for line in path.read_text().splitlines() if json.loads(line).get("error") is not None)
        L.append(
            f"| {name} | {len(ok)} | {100 * st.mean(rep.values()):.1f} | {100 * st.mean(app.values()):.1f} | "
            f"{s['diff']:+.1f} [{s['ci'][0]:+.1f}, {s['ci'][1]:+.1f}] | {a_only} / {b_only} | {s['p']:.2g} | "
            f"{st.mean(sr):.2f} / {max(sr)} | {st.mean(sa):.2f} / {max(sa)} | "
            f"{100 * st.mean(e['set_precision'] for e in er):.1f} / {100 * st.mean(e['set_precision'] for e in ea):.1f} | "
            f"{100 * st.mean(e['recall'] for e in er):.1f} / {100 * st.mean(e['recall'] for e in ea):.1f} | "
            f"{sum(abstains(r['response']) for r in ok)} / {sum(abstains(r['append']['response']) for r in ok)} | "
            f"{cost:.2f} |")
        if errors or len(ok) != len(rows):
            L.append(f"|  | note: {errors} errored rows; {len(rows) - len(ok)} rows without a valid judge score on both answers |")
    out = R / "PAIRED_APPEND_RESULTS.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
