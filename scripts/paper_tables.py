"""Numbers for the revised paper tables, computed from the result files (no API calls).
Per method: Judge-EM (from the eval reports), set precision, P@k, recall, mean |E| (same rules as evidence_ttests.py).
Usage: python scripts/paper_tables.py T1   (also T2, T3, T6, T9, T10)
Tables 4, 5, 7 and 8 have their own scripts and reports; see RESULTS.md."""
import json, re, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RELEASED, REPO, evidence_metrics, experiments, method_of, parse_inputs, passage_title, read_csv

R = REPO / "results" / "rerun_evidence_cap"; TW = R / "thesis_wide"; EC = RELEASED / "experiment_comparison"
NAMES = {"basic": "Basic RAG", "self": "Self-RAG", "crag": "CRAG"}

def csv_ev(rows, exp, k):
    out = {}
    for r in rows:
        q = parse_inputs(r)
        try: o = json.loads(r[f"{exp}_outputs"]) or {}
        except Exception: o = {}
        docs = o.get("docs_to_use") or o.get("retrieved_docs_list") or []
        out[r["id"]] = evidence_metrics([passage_title(d if isinstance(d, str) else str(d), q["gold_titles"]) for d in docs], q["gold_titles"], k)
    return out

def summ(ev):
    v = list(ev.values())
    return dict(sp=100*st.mean(e["set_precision"] for e in v), pk=100*st.mean(e["p_at_k"] for e in v),
                rec=100*st.mean(e["recall"] for e in v), E=st.mean(e["E_raw"] for e in v), n=len(v))  # |E| = passages passed to the generator

def eval_md(path):
    t = (R / path).read_text()
    seal = float(re.search(r"Capped SEAL: \*\*([\d.]+)%", t).group(1))
    base = {}
    for name, n, acc, diff, lo, hi, praw, pholm in re.findall(
            r"^\| (Basic RAG|Self-RAG|CRAG) \| (\d+) \| ([\d.]+) \| [\d.]+ \| ([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\] \| \d+ / \d+ \| ([\d.e+-]+) \| ([\d.e+-]+) \|", t, re.M):
        base[name] = dict(acc=float(acc), n=int(n), diff=float(diff), ci=(float(lo), float(hi)), p=float(praw), p_holm=float(pholm))
    return seal, base

T1 = [("gpt-4o-mini", TW / "k_1__seal_k_1_model_4_o_mini.csv", "hotpotqa_4o-mini_k1_L5.jsonl", "eval_hotpotqa_4o-mini_k1_L5.md"),
      ("gpt-4o",      EC / "k_1/seal_k_1_model_4_o.csv",       "hotpotqa_4o_k1_L5.jsonl",      "eval_hotpotqa_4o_k1_L5.md"),
      ("gpt-4.1-mini",TW / "k_1__seal_k_1_model_4.1_mini.csv", "hotpotqa_4.1-mini_k1_L5.jsonl", "eval_hotpotqa_4.1-mini_k1_L5.md"),
      ("gpt-4.1",     TW / "k_1__seal_k_1_model_4.1.csv",      "hotpotqa_4.1_k1_L5.jsonl",     "eval_hotpotqa_4.1_k1_L5.md")]

def table(cfgs, k):
    out = []
    for model, csvp, jl, md in cfgs:
        rows = read_csv(csvp); exps = {method_of(e): e for e in experiments(rows[0])}
        seal_acc, base = eval_md(md)
        seal_ev = {}
        for l in (R / jl).read_text().splitlines():
            r = json.loads(l)
            if r.get("error") is None: seal_ev[r["id"]] = evidence_metrics(r["evidence_titles"], r["gold_titles"], k)
        for m in ("basic", "self", "crag"):
            s = summ(csv_ev(rows, exps[m], k)); b = base[NAMES[m]]
            out.append(dict(model=model, method=NAMES[m], acc=b["acc"], n_acc=b["n"], **s))
        best = max(base.items(), key=lambda kv: kv[1]["acc"])
        out.append(dict(model=model, method="SEAL-RAG", acc=seal_acc, **summ(seal_ev), best=best[0], **{f"best_{x}": best[1][x] for x in ("diff", "ci", "p_holm")},
                        max_holm=max(v["p_holm"] for v in base.values())))
    return out

if __name__ == "__main__":
    which = sys.argv[1]
    if which != "T1": pass
    res = table(T1, 1) if which == "T1" else []
    for r in res:
        extra = f"  best={r['best']} diff={r['best_diff']:+.1f} CI={r['best_ci']} Holm={r['best_p_holm']:.2g} maxHolm={r['max_holm']:.2g}" if r["method"] == "SEAL-RAG" else f"  n_acc={r['n_acc']}"
        print(f"{r['model']:12s} {r['method']:9s} acc {r['acc']:5.1f}  setP {r['sp']:5.1f}  P@k {r['pk']:5.1f}  rec {r['rec']:5.1f}  |E| {r['E']:.2f}  n_ev={r['n']}{extra}")

# ---------------- Table 2 (HotpotQA k=3, original runs; accuracy from the released CSV judge column) ----------------
T2 = [("gpt-4o-mini", TW / "k_3__seal_k_3_model_4_o_mini.csv"), ("gpt-4o", EC / "k_3/seal_k_3_model_4_o.csv"),
      ("gpt-4.1-mini", TW / "k_3__seal_k_3_model_4_1_mini.csv"), ("gpt-4.1", TW / "k_3__seal_k_3_model_4_1.csv")]

def table_csv(cfgs, k):
    from evaluate import paired
    from common import to_bool
    from statsmodels.stats.multitest import multipletests
    out = []
    for model, csvp in cfgs:
        rows = read_csv(csvp); exps = {method_of(e): e for e in experiments(rows[0])}
        acc = {m: {r["id"]: to_bool(r.get(f"{exps[m]}_final_answer_correct")) for r in rows} for m in ("seal", "basic", "self", "crag")}
        stats = {m: paired(acc["seal"], acc[m]) for m in ("basic", "self", "crag")}
        holm = dict(zip(stats, multipletests([s["p"] for s in stats.values()], method="holm")[1]))
        for m in ("basic", "self", "crag"):
            v = [x for x in acc[m].values() if x is not None]
            out.append(dict(model=model, method=NAMES[m], acc=100 * sum(v) / len(v), n_acc=len(v), **summ(csv_ev(rows, exps[m], k)),
                            vs=stats[m], p_holm=holm[m]))
        v = [x for x in acc["seal"].values() if x is not None]
        best = max(("basic", "self", "crag"), key=lambda m: out[-3 + ("basic", "self", "crag").index(m)]["acc"])
        out.append(dict(model=model, method="SEAL-RAG", acc=100 * sum(v) / len(v), n_acc=len(v), **summ(csv_ev(rows, exps["seal"], k)),
                        best=NAMES[best], best_diff=stats[best]["diff"], best_ci=stats[best]["ci"], best_p_holm=holm[best], max_holm=max(holm.values())))
    return out

if __name__ == "__main__" and sys.argv[1] == "T2":
    for r in table_csv(T2, 3):
        extra = (f"  best={r['best']} diff={r['best_diff']:+.1f} CI=[{r['best_ci'][0]:+.1f}, {r['best_ci'][1]:+.1f}] Holm={r['best_p_holm']:.2g} maxHolm={r['max_holm']:.2g}"
                 if r["method"] == "SEAL-RAG" else f"  vsSEAL diff={r['vs']['diff']:+.1f} p raw={r['vs']['p']:.2g} Holm={r['p_holm']:.2g}")
        print(f"{r['model']:12s} {r['method']:9s} acc {r['acc']:5.1f} (n={r['n_acc']})  setP {r['sp']:5.1f}  P@k {r['pk']:5.1f}  rec {r['rec']:5.1f}  |E| {r['E']:.2f}{extra}")

# ---------------- Table 3 (2WikiMultiHopQA, N=200, reruns with the fixed code; baselines = original CSVs) ----------------
from common import RELEASED_CSV
T3 = [(k, m, RELEASED / RELEASED_CSV[("2wiki", m, k)], jl, md) for k, m, jl, md in [
      (1, "gpt-4o-mini", "pilot_2wiki_4o-mini_k1_L5.jsonl", "eval_pilot_2wiki_4o-mini_k1_L5.md"),
      (1, "gpt-4o",      "pilotB_2wiki_4o_k1_L5.jsonl",     "eval_pilotB_2wiki_4o_k1_L5.md"),
      (3, "gpt-4o-mini", "2wiki_4o-mini_k3_L5.jsonl",       "eval_2wiki_4o-mini_k3_L5.md"),
      (3, "gpt-4o",      "2wiki_4o_k3_L5.jsonl",            "eval_2wiki_4o_k3_L5.md"),
      (5, "gpt-4o-mini", "k5_replace_2wiki_4o-mini_L5.jsonl", "eval_k5_replace.md"),
      (5, "gpt-4o",      "2wiki_4o_k5_L5.jsonl",            "eval_2wiki_4o_k5_L5.md")]]

if __name__ == "__main__" and sys.argv[1] == "T3":
    for k, model, csvp, jl, md in T3:
        for r in table([(model, csvp, jl, md)], k):
            extra = (f"  best={r['best']} diff={r['best_diff']:+.1f} CI=[{r['best_ci'][0]:+.1f}, {r['best_ci'][1]:+.1f}] Holm={r['best_p_holm']:.2g} maxHolm={r['max_holm']:.2g}"
                     if r["method"] == "SEAL-RAG" else f"  n_acc={r['n_acc']}")
            print(f"k={k} {model:12s} {r['method']:9s} acc {r['acc']:5.1f}  setP {r['sp']:5.1f}  rec {r['rec']:5.1f}  |E| {r['E']:.2f}  n_ev={r['n']}{extra}")

# ---------------- Table 6 (component ablations, gpt-4o-mini, k=1, L=5 unless stated) ----------------
ABSTAIN = re.compile(r"\b(don't|do not) know\b|\bunknown\b", re.I)
def _abst(t): return bool(ABSTAIN.search(str(t or "").replace("’", "'")))

def jl_rows(name):
    out = {}
    for l in (R / name).read_text().splitlines():
        r = json.loads(l)
        if r.get("error") is None: out[r["id"]] = r
    return out

def from_jl(name):
    rows = jl_rows(name)
    toks = [r["prompt_tokens"] + r["completion_tokens"] for r in rows.values()]
    return ({i: r.get("judge_score") for i, r in rows.items()}, {i: r.get("response") for i, r in rows.items()}, st.mean(toks))

def from_csv(path, pick):
    from common import to_bool
    rows = read_csv(path); e = pick(experiments(rows[0]))
    acc, ans = {}, {}
    for r in rows:
        acc[r["id"]] = to_bool(r.get(f"{e}_final_answer_correct"))
        try: o = json.loads(r[f"{e}_outputs"]) or {}
        except Exception: o = {}
        ans[r["id"]] = o.get("output") or o.get("answer") or o.get("response") or o.get("generation") or ""
    return acc, ans, None

def T6():
    from evaluate import paired
    out = {}
    hp_csv = TW / "k_1__seal_k_1_model_4_o_mini.csv"
    wk_csv = RELEASED / RELEASED_CSV[("2wiki", "gpt-4o-mini", 1)]
    basic = lambda ex: [e for e in ex if method_of(e) == "basic"][0]
    V = {"hotpotqa": {
            "Basic RAG": from_csv(hp_csv, basic),
            "Basic RAG + SEAL prompt": from_jl("control_basic_seal_prompt_hotpotqa_4o-mini_k1.jsonl"),
            "No loop, no ledger": from_jl("hotpotqa_4o-mini_k1_L0_noledger.jsonl"),
            "No loop, ledger (L=0)": from_csv(RELEASED / "ablations/Seal-RAG-Ablations - k_1_model_4_o_mini.csv", lambda ex: [e for e in ex if "max_loop_0" in e][0]),
            "Loop, no ledger": from_jl("hotpotqa_4o-mini_k1_L5_noledger.jsonl"),
            "Full SEAL-RAG": from_jl("hotpotqa_4o-mini_k1_L5.jsonl")},
         "2wiki": {
            "Basic RAG": from_csv(wk_csv, basic),
            "No loop, no ledger": from_jl("2wiki_4o-mini_k1_L0_noledger.jsonl"),
            "No loop, ledger (L=0)": from_jl("2wiki_4o-mini_k1_L0.jsonl"),
            "Loop, no ledger": from_jl("abl_no_ledger_2wiki_4o-mini_k1_L5.jsonl"),
            "Full SEAL-RAG": from_jl("pilot_2wiki_4o-mini_k1_L5.jsonl"),
            "Full, no sufficiency gate": from_jl("abl_no_gate_2wiki_4o-mini_k1_L5.jsonl")}}
    for ds, vs in V.items():
        print("==", ds)
        for name, (acc, ans, tok) in vs.items():
            v = {i: a for i, a in acc.items() if a is not None}
            answered = [i for i in v if not _abst(ans.get(i))]
            cwa = 100 * sum(bool(v[i]) for i in answered) / len(answered) if answered else float("nan")
            print(f"  {name:28s} acc {100*sum(map(bool,v.values()))/len(v):5.1f} n={len(v)} answered {len(answered)} cwa {cwa:5.1f}" + (f" tokens {tok:,.0f}" if tok else ""))
        pairs = [("Loop, no ledger", "No loop, no ledger"), ("Full SEAL-RAG", "Loop, no ledger"), ("Full SEAL-RAG", "No loop, ledger (L=0)"),
                 ("No loop, no ledger", "Basic RAG"), ("Loop, no ledger", "Basic RAG"), ("Full SEAL-RAG", "Basic RAG"),
                 ("Basic RAG + SEAL prompt", "Basic RAG"), ("Full SEAL-RAG", "Full, no sufficiency gate")]
        for a, b in pairs:
            if a in vs and b in vs:
                s = paired(vs[a][0], vs[b][0])
                print(f"    {a} - {b}: {s['diff']:+.1f} [{s['ci'][0]:+.1f}, {s['ci'][1]:+.1f}] p={s['p']:.2g} n={s['n']}")

if __name__ == "__main__" and sys.argv[1] == "T6":
    T6()

# ---------------- Table 9 (cost per question, HotpotQA k=1, N=1,000) ----------------
def _valid_rows(name):
    """Last valid (error-free) record per question id."""
    out = {}
    for l in (R / name).read_text().splitlines():
        if l.strip():
            r = json.loads(l)
            if r.get("error") is None: out[r["id"]] = r
    return list(out.values())

def cost_row(name):
    rows = _valid_rows(name)
    calls = [r["n_llm_calls"] for r in rows]
    return dict(n=len(rows), tokens=st.mean(r["prompt_tokens"] + r["completion_tokens"] for r in rows),
                calls=st.mean(calls), cmin=min(calls), cmax=max(calls),
                latency=st.mean(r["latency_s"] for r in rows), cost=st.mean(r["cost_usd"] for r in rows))

def T9():
    import numpy as np
    seal5, base5 = eval_md("eval_hotpotqa_4o_k1_L5.md")
    seal1, _ = eval_md("eval_hotpotqa_4o_k1_L1.md")
    mini5, _ = eval_md("eval_hotpotqa_4o-mini_k1_L5.md")
    rows = [("Basic RAG", base5["Basic RAG"]["acc"], "cost_basic_rag_hotpotqa_4o_k1.jsonl"),
            ("CRAG", base5["CRAG"]["acc"], "cost_crag_hotpotqa_4o_k1.jsonl"),
            ("Self-RAG", base5["Self-RAG"]["acc"], "cost_self_rag_hotpotqa_4o_k1.jsonl"),
            ("SEAL-RAG, L=1", seal1, "hotpotqa_4o_k1_L1.jsonl"),
            ("SEAL-RAG, L=5", seal5, "hotpotqa_4o_k1_L5.jsonl"),
            ("SEAL-RAG, L=5, gpt-4o-mini", mini5, "hotpotqa_4o-mini_k1_L5.jsonl")]
    for name, acc, f in rows:
        c = cost_row(f)
        print(f"{name:27s} acc {acc:5.1f}  tokens {c['tokens']:7,.0f}  calls {c['calls']:.1f} ({c['cmin']}-{c['cmax']})  "
              f"latency {c['latency']:5.1f}s  cost ${c['cost']:.4f}  n={c['n']}")
    # Latency for SEAL-RAG L=5 (gpt-4o): separate 200-question run, with a paired check against the full run.
    lat = _valid_rows("latency_hotpotqa_4o_k1_L5_200q.jsonl"); full = {r["id"]: r for r in _valid_rows("hotpotqa_4o_k1_L5.jsonl")}
    x = np.array([r["latency_s"] for r in lat]); rng = np.random.default_rng(20250101)
    boots = [rng.choice(x, len(x)).mean() for _ in range(10_000)]
    print(f"L=5 latency (200 q): mean {x.mean():.1f}s, 95% bootstrap CI {np.percentile(boots, 2.5):.1f}-{np.percentile(boots, 97.5):.1f}, median {np.median(x):.1f}")
    same = [i for i in (r["id"] for r in lat) if i in full]
    print(f"  same {len(same)} questions in the full run: tokens {st.mean(full[i]['prompt_tokens'] + full[i]['completion_tokens'] for i in same):,.0f} "
          f"(200-q run {st.mean(r['prompt_tokens'] + r['completion_tokens'] for r in lat):,.0f}); accuracy {100 * st.mean(bool(full[i]['judge_score']) for i in same):.1f} "
          f"(200-q run {100 * st.mean(bool(r['judge_score']) for r in lat):.1f})")
    # SEAL-RAG with gpt-4o-mini vs the gpt-4o baselines (same 1,000 questions).
    from evaluate import paired
    from common import to_bool
    mini = {r["id"]: r.get("judge_score") for r in _valid_rows("hotpotqa_4o-mini_k1_L5.jsonl")}
    rows4o = read_csv(EC / "k_1/seal_k_1_model_4_o.csv"); ex = {method_of(e): e for e in experiments(rows4o[0])}
    for m in ("self", "crag"):
        b = {r["id"]: to_bool(r.get(f"{ex[m]}_final_answer_correct")) for r in rows4o}
        s = paired(mini, b)
        print(f"SEAL-RAG gpt-4o-mini vs {NAMES[m]} gpt-4o: {s['diff']:+.1f} pp, exact McNemar p = {s['p']:.2g} (n={s['n']})")

if __name__ == "__main__" and sys.argv[1] == "T9":
    T9()

# ---------------- Table 10 (rerank 20 -> k vs SEAL-RAG, 2WikiMultiHopQA, gpt-4o-mini) ----------------
def T10():
    from evaluate import paired
    for k, rr, seal in [(1, "rerank20_2wiki_4o-mini_k1.jsonl", "pilot_2wiki_4o-mini_k1_L5.jsonl"),
                        (5, "rerank20_2wiki_4o-mini_k5.jsonl", "k5_replace_2wiki_4o-mini_L5.jsonl")]:
        r_rows = {r["id"]: r for r in _valid_rows(rr)}; s_rows = {r["id"]: r for r in _valid_rows(seal)}
        complete = {i for i, r in r_rows.items() if {norm(g) for g in r["gold_titles"]} <= {norm(t) for t in r["pool_titles"]}}
        for label, ids in [("all", set(r_rows)), ("complete pool", complete), ("incomplete pool", set(r_rows) - complete)]:
            s = paired({i: s_rows[i]["judge_score"] for i in ids if i in s_rows}, {i: r_rows[i]["judge_score"] for i in ids})
            print(f"k={k} {label:16s} n={s['n']:3d}  rerank {s['acc_b']:5.1f}  SEAL {s['acc_a']:5.1f}  diff {s['diff']:+5.1f}  p={s['p']:.2g}")
        for name, f in [("rerank", rr), ("SEAL-RAG", seal)]:
            c = cost_row(f)
            print(f"   {name:8s} tokens {c['tokens']:7,.0f}  calls {c['calls']:.1f}  cost ${c['cost']:.4f}")

if __name__ == "__main__" and sys.argv[1] == "T10":
    from common import norm
    T10()
