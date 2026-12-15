"""Evaluate a rerun JSONL against the released baselines and the old SEAL run (same question IDs).

Usage:
  python scripts/evaluate.py --run results/rerun_evidence_cap/2wiki_4o-mini_k1_L5.jsonl \
      --dataset 2wiki --model gpt-4o-mini --k 1 --out results/rerun_evidence_cap/eval_2wiki_4o-mini_k1.md

Statistics: accuracy with 95% bootstrap CI (10,000 resamples, seed 20250101); paired accuracy
differences with paired-bootstrap CI; exact McNemar (statsmodels); Holm correction across the
baselines of this config (raw and adjusted p reported). Invalid judge outputs / errors are excluded pairwise.
"""
import argparse
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (RELEASED, RELEASED_CSV, evidence_metrics, experiments, method_of,  # noqa: E402
                    read_csv, to_bool, to_float)

SEED, B = 20250101, 10_000
BASELINE_NAMES = {"basic": "Basic RAG", "self": "Self-RAG", "crag": "CRAG"}


def boot_ci(x):
    x = np.asarray(x, dtype=float)
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    m = x[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def paired(a: dict, b: dict):
    """a, b: id -> bool. Returns stats for a - b on common valid ids."""
    ids = sorted(i for i in a if i in b and a[i] is not None and b[i] is not None)
    x = np.array([a[i] for i in ids], dtype=float)
    y = np.array([b[i] for i in ids], dtype=float)
    a_only = int(((x == 1) & (y == 0)).sum())
    b_only = int(((x == 0) & (y == 1)).sum())
    both = int(((x == 1) & (y == 1)).sum())
    neither = int(((x == 0) & (y == 0)).sum())
    p = float(mcnemar([[both, a_only], [b_only, neither]], exact=True).pvalue) if ids else float("nan")
    lo, hi = boot_ci(x - y) if ids else (float("nan"), float("nan"))
    return {"n": len(ids), "acc_a": 100 * x.mean() if ids else float("nan"), "acc_b": 100 * y.mean() if ids else float("nan"),
            "diff": 100 * (x - y).mean() if ids else float("nan"), "ci": (100 * lo, 100 * hi),
            "a_only": a_only, "b_only": b_only, "p": p}


def pct(v, nd=1):
    return f"{v:.{nd}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--released-csv", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--old-seal-exp", default=None, help="which SEAL column in the released CSV is the 'old SEAL' (default: the only one)")
    ap.add_argument("--compare-run", default=None, help="another rerun JSONL (e.g. capped SEAL) for a paired comparison")
    a = ap.parse_args()
    k = a.k

    rows = [json.loads(l) for l in Path(a.run).read_text().splitlines() if l.strip()]
    all_rows = rows  # every attempt, kept for cost accounting
    ok_by_id = {r["id"]: r for r in rows if r.get("error") is None}          # a saved answer wins
    err_by_id = {r["id"]: r for r in rows if r.get("error") is not None and r["id"] not in ok_by_id}
    ok, errors = list(ok_by_id.values()), list(err_by_id.values())
    rows = ok + errors  # one row per question
    invalid = [r for r in ok if r.get("judge_score") is None]
    new = {r["id"]: r.get("judge_score") for r in ok}
    for r in errors:
        new[r["id"]] = None

    rel_path = Path(a.released_csv) if a.released_csv else RELEASED / RELEASED_CSV[(a.dataset, a.model, a.k)]
    rel = read_csv(rel_path)
    exps = experiments(rel[0])
    ids_run = {r["id"] for r in rows}
    rel = [r for r in rel if r["id"] in ids_run]
    method_cols = {method_of(e): e for e in exps}
    if a.old_seal_exp:
        method_cols["seal"] = a.old_seal_exp
    corr = {m: {r["id"]: to_bool(r.get(f"{e}_final_answer_correct")) for r in rel} for m, e in method_cols.items()}

    # ---- accuracy
    valid = [bool(v) for v in new.values() if v is not None]
    acc = 100 * st.mean(valid) if valid else float("nan")
    lo, hi = boot_ci(valid) if valid else (float("nan"), float("nan"))

    # ---- evidence
    ev = [evidence_metrics(r["evidence_titles"], r["gold_titles"], k) for r in ok]
    sizes = [r["evidence_size"] for r in ok]
    over = sum(s > k for s in sizes)
    empty = sum(s == 0 for s in sizes)

    # ---- paired vs baselines (Holm within config)
    base = [(m, paired(new, corr[m])) for m in ("basic", "self", "crag") if m in corr]
    if base:
        _, p_adj, _, _ = multipletests([s["p"] for _, s in base], method="holm")
        for (m, s), pa in zip(base, p_adj):
            s["p_holm"] = float(pa)
    best_m, best_s = max(base, key=lambda t: t[1]["acc_b"]) if base else (None, None)
    if not base:
        print("NOTE: no baseline columns in the released CSV; paired baseline tests skipped.")

    # ---- old vs new SEAL
    old_exp = method_cols.get("seal")
    old_size = {}
    for r in rel:
        try:
            o = json.loads(r[f"{old_exp}_outputs"]) or {}
        except Exception:  # noqa: BLE001
            o = {}
        old_size[r["id"]] = len(o.get("docs_to_use") or [])
    ovn_all = paired(new, corr["seal"])
    sub_over = {i: v for i, v in new.items() if old_size.get(i, 0) > k}
    sub_in = {i: v for i, v in new.items() if old_size.get(i, 0) <= k}
    ovn_over = paired(sub_over, corr["seal"])
    ovn_in = paired(sub_in, corr["seal"])

    # ---- cost
    def mean_of(xs):
        xs = [x for x in xs if x is not None]
        return st.mean(xs) if xs else float("nan")
    seal_cost = {
        "tokens": mean_of([r["prompt_tokens"] + r["completion_tokens"] for r in ok]),
        "prompt": mean_of([r["prompt_tokens"] for r in ok]), "completion": mean_of([r["completion_tokens"] for r in ok]),
        "usd": mean_of([r["cost_usd"] for r in ok]), "lat": mean_of([r["latency_s"] for r in ok]),
        "calls": mean_of([r["n_llm_calls"] for r in ok]), "judge_usd": sum((r.get("judge_cost_usd") or 0) for r in all_rows),
        "total_usd": sum((r.get("cost_usd") or 0) + (r.get("judge_cost_usd") or 0) + (r.get("failed_attempt_cost_usd") or 0) for r in all_rows),
    }
    rel_cost = {}
    for m, e in method_cols.items():
        rel_cost[m] = {f: mean_of([to_float(r.get(f"{e}_{f}")) for r in rel]) for f in ("tokens", "latency", "total_cost")}

    # ---- ledger leakage
    leak = [r["ledger_outside_E"] for r in ok]
    leak_pos = sum(x > 0 for x in leak)

    # ---- pre-registered criteria
    crit = [
        ("1. Cap: all rows |E| <= k (hard)", f"{len(ok) - over}/{len(ok)} rows; {len(errors)} errored rows",
         over == 0 and len(ok) > 0),
        ("2. Validity: <= 2 errors or invalid judge outputs", f"{len(errors)} errors + {len(invalid)} invalid",
         len(errors) + len(invalid) <= 2),
    ]
    if best_s:
        crit.append((f"3. Claim: beats best baseline ({BASELINE_NAMES[best_m]}, {pct(best_s['acc_b'])}%) with Holm p < 0.05",
                     f"diff {best_s['diff']:+.1f} pp, Holm p = {best_s['p_holm']:.2g}",
                     best_s["diff"] > 0 and best_s["p_holm"] < 0.05))
    crit.append(("4. Change vs old SEAL (report; |diff| <= ~2 pp is noise)",
                 f"old {pct(ovn_all['acc_b'])}% -> new {pct(ovn_all['acc_a'])}% ({ovn_all['diff']:+.1f} pp)", None))

    L = []
    w = L.append
    cfg = ok[0]["config"] if ok else {}
    w(f"# Evaluation: {a.dataset} / {a.model} / k={k} / L={cfg.get('L')} / ablation={cfg.get('ablation', 'none')}")
    w("")
    w(f"- Run file: `{a.run}` ({len(rows)} rows; commit `{(ok[0]['commit'] if ok else '')[:7]}`)")
    w(f"- Paired with: `{rel_path.name}` (old SEAL column `{old_exp}`)")
    w(f"- Models seen: {sorted({m for r in ok for m in r.get('models_seen', [])})}; judge: "
      f"{sorted({m for r in ok for m in r.get('judge_model_seen', [])})}; judge prompt sha `{ok[0].get('judge_prompt_sha') if ok else ''}`")
    w("")
    w("## Pre-registered criteria")
    w("| Criterion | Result | Verdict |")
    w("|---|---|---|")
    for name, res, v in crit:
        w(f"| {name} | {res} | {'PASS' if v else ('FAIL' if v is False else 'report')} |")
    w("")
    w("## Accuracy (judge)")
    w(f"Capped SEAL: **{pct(acc)}%** (95% bootstrap CI {pct(100 * lo)}–{pct(100 * hi)}), n valid = {len(valid)}/{len(rows)}")
    w("")
    w("## Evidence (title-level; strip+casefold normalisation; dedup by title; empty set -> precision 0)")
    w("| mean \\|E\\| | max \\|E\\| | rows \\|E\\| > k | rows \\|E\\| = 0 | set precision | P@k | recall | F1 |")
    w("|---|---|---|---|---|---|---|---|")
    w(f"| {st.mean(sizes):.2f} | {max(sizes)} | {over} ({100 * over / len(sizes):.1f}%) | {empty} | "
      f"{pct(100 * st.mean(e['set_precision'] for e in ev))} | {pct(100 * st.mean(e['p_at_k'] for e in ev))} | "
      f"{pct(100 * st.mean(e['recall'] for e in ev))} | {pct(100 * st.mean(e['f1'] for e in ev))} |")
    w("")
    w("## Paired comparison vs baselines (same IDs; exact McNemar; Holm across the baselines of this config)")
    w("| Baseline | n | baseline acc | SEAL acc | diff (pp) [95% CI] | SEAL-only / base-only correct | p raw | p Holm |")
    w("|---|---|---|---|---|---|---|---|")
    for m, s in base:
        w(f"| {BASELINE_NAMES[m]} | {s['n']} | {pct(s['acc_b'])} | {pct(s['acc_a'])} | {s['diff']:+.1f} "
          f"[{s['ci'][0]:+.1f}, {s['ci'][1]:+.1f}] | {s['a_only']} / {s['b_only']} | {s['p']:.2g} | {s['p_holm']:.2g} |")
    w("")
    w("## Old (uncapped) SEAL vs new (capped) SEAL")
    w("| Subset | n | old acc | new acc | diff (pp) [95% CI] | old correct -> new wrong | old wrong -> new correct | McNemar p |")
    w("|---|---|---|---|---|---|---|---|")
    for name, s in (("All", ovn_all), (f"old \\|E\\| > k", ovn_over), (f"old \\|E\\| <= k", ovn_in)):
        w(f"| {name} | {s['n']} | {pct(s['acc_b'])} | {pct(s['acc_a'])} | {s['diff']:+.1f} [{s['ci'][0]:+.1f}, {s['ci'][1]:+.1f}] | "
          f"{s['b_only']} | {s['a_only']} | {s['p']:.2g} |")
    w("")
    if a.compare_run:
        other = [json.loads(l) for l in Path(a.compare_run).read_text().splitlines() if l.strip()]
        oth = {r["id"]: (r.get("judge_score") if r.get("error") is None else None) for r in other}
        s2 = paired(new, oth)
        oth_ok = [r for r in other if r.get("error") is None]
        w(f"## Paired comparison vs `{Path(a.compare_run).name}` (ablation: {oth_ok[0]['config'].get('ablation', 'none') if oth_ok else '?'})")
        w("| n | this run | compare run | diff (pp) [95% CI] | this-only / compare-only correct | McNemar p |")
        w("|---|---|---|---|---|---|")
        w(f"| {s2['n']} | {pct(s2['acc_a'])} | {pct(s2['acc_b'])} | {s2['diff']:+.1f} [{s2['ci'][0]:+.1f}, {s2['ci'][1]:+.1f}] | "
          f"{s2['a_only']} / {s2['b_only']} | {s2['p']:.2g} |")
        w(f"Compare run: mean tokens {mean_of([r['prompt_tokens'] + r['completion_tokens'] for r in oth_ok]):.0f}, "
          f"mean \\|E\\| {mean_of([r['evidence_size'] for r in oth_ok]):.2f}, mean loops {mean_of([r['repair_loop_count'] for r in oth_ok]):.2f}.")
        w("")
    w("## Cost per query")
    w("New SEAL counts every LLM call via callbacks (prompt+completion tokens, OpenAI list prices; embeddings excluded, negligible). "
      "Released columns are LangSmith's per-trace totals.")
    w("| Method | mean tokens | mean $ | mean latency (s) | LLM calls |")
    w("|---|---|---|---|---|")
    w(f"| **SEAL (capped, new)** | {seal_cost['tokens']:.0f} ({seal_cost['prompt']:.0f} in / {seal_cost['completion']:.0f} out) | "
      f"{seal_cost['usd']:.4f} | {seal_cost['lat']:.1f} | {seal_cost['calls']:.1f} |")
    for m in ("seal", "basic", "self", "crag"):
        if m in rel_cost:
            c = rel_cost[m]
            name = "SEAL (old, released)" if m == "seal" else BASELINE_NAMES[m] + " (released)"
            w(f"| {name} | {c['tokens']:.0f} | {c['total_cost']:.4f} | {c['latency']:.1f} | n/a |")
    w("")
    w(f"Total spend for this run: ${seal_cost['total_usd']:.4f} (judge ${seal_cost['judge_usd']:.4f}).")
    w("")
    w("## Ledger leakage")
    w(f"Mean fraction of ledger entities (passed to the generator) whose source doc is NOT in E: **{pct(100 * st.mean(leak))}%**; "
      f"questions with any such entity: **{leak_pos}/{len(leak)} ({pct(100 * leak_pos / len(leak))}%)**.")
    w(f"Ledger source: {sum(r['ledger_source'] == 'relevance_entities' for r in ok)} rows from ranker-selected entities, "
      f"{sum(r['ledger_source'] == 'cached_entities' for r in ok)} from all cached entities. Mean ledger size {st.mean(r['ledger_size'] for r in ok):.1f}; "
      f"mean pool size {st.mean(r['pool_size'] for r in ok):.2f}; mean repair loops {st.mean(r['repair_loop_count'] for r in ok):.2f}.")
    w("")
    w("## Errors / invalid judge outputs")
    if not errors and not invalid:
        w("None.")
    for r in errors:
        w(f"- ERROR `{r['id']}`: {r['error']}")
    for r in invalid:
        w(f"- INVALID JUDGE `{r['id']}`: {r.get('judge_error')}")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
