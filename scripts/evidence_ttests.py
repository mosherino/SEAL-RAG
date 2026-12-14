"""Paired t-tests (SEAL vs each baseline) for set precision, P@k, recall; Holm across the baselines of a config, per metric."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RELEASED, REPO, evidence_metrics, experiments, method_of, parse_inputs, passage_title, read_csv
from scipy.stats import ttest_rel
from statsmodels.stats.multitest import multipletests
import numpy as np
R = REPO / "results" / "rerun_evidence_cap"; TW = R / "thesis_wide"; EC = RELEASED / "experiment_comparison"
NAMES = {"basic": "Basic", "self": "Self-RAG", "crag": "CRAG"}
METRICS = ["set_precision", "p_at_k", "recall"]

def csv_evidence(rows, exp, k):
    out = {}
    for r in rows:
        q = parse_inputs(r)
        try: o = json.loads(r[f"{exp}_outputs"]) or {}
        except Exception: o = {}
        docs = o.get("docs_to_use") or o.get("retrieved_docs_list") or []
        out[r["id"]] = evidence_metrics([passage_title(d if isinstance(d, str) else str(d), q["gold_titles"]) for d in docs], q["gold_titles"], k)
    return out

def run(table, label, k, csv_path, seal_jsonl=None):
    rows = read_csv(csv_path)
    exps = {method_of(e): e for e in experiments(rows[0])}
    if seal_jsonl:
        seal = {}
        for l in (R / seal_jsonl).read_text().splitlines():
            r = json.loads(l)
            if r.get("error") is None: seal[r["id"]] = evidence_metrics(r["evidence_titles"], r["gold_titles"], k)
    else:
        seal = csv_evidence(rows, exps["seal"], k)
    base = {m: csv_evidence(rows, exps[m], k) for m in ("basic", "self", "crag") if m in exps}
    out = []
    for metric in METRICS:
        res = []
        for m, ev in base.items():
            ids = [i for i in seal if i in ev]
            a = np.array([seal[i][metric] for i in ids]); b = np.array([ev[i][metric] for i in ids])
            p = ttest_rel(a, b).pvalue if np.any(a != b) else 1.0
            res.append((m, len(ids), 100 * a.mean(), 100 * b.mean(), p))
        padj = multipletests([x[4] for x in res], method="holm")[1]
        for (m, n, sa, sb, p), pa in zip(res, padj):
            out.append(dict(table=table, cfg=label, metric=metric, base=NAMES[m], n=n, seal=sa, other=sb, diff=sa - sb, p=p, p_holm=pa))
    return out

CFG = [
 ("T1", "HotpotQA k=1 gpt-4o-mini", 1, TW / "k_1__seal_k_1_model_4_o_mini.csv", "hotpotqa_4o-mini_k1_L5.jsonl"),
 ("T1", "HotpotQA k=1 gpt-4o",      1, EC / "k_1/seal_k_1_model_4_o.csv",       "hotpotqa_4o_k1_L5.jsonl"),
 ("T1", "HotpotQA k=1 gpt-4.1-mini",1, TW / "k_1__seal_k_1_model_4.1_mini.csv", "hotpotqa_4.1-mini_k1_L5.jsonl"),
 ("T1", "HotpotQA k=1 gpt-4.1",     1, TW / "k_1__seal_k_1_model_4.1.csv",      "hotpotqa_4.1_k1_L5.jsonl"),
 ("T2", "HotpotQA k=3 gpt-4o-mini", 3, TW / "k_3__seal_k_3_model_4_o_mini.csv", None),
 ("T2", "HotpotQA k=3 gpt-4o",      3, EC / "k_3/seal_k_3_model_4_o.csv",       None),
 ("T2", "HotpotQA k=3 gpt-4.1-mini",3, TW / "k_3__seal_k_3_model_4_1_mini.csv", None),
 ("T2", "HotpotQA k=3 gpt-4.1",     3, TW / "k_3__seal_k_3_model_4_1.csv",      None),
 ("T3", "2Wiki k=1 gpt-4o-mini", 1, EC / "2WikiMultihopQA/seal_rag_k_1_model_4o_mini.csv", "pilot_2wiki_4o-mini_k1_L5.jsonl"),
 ("T3", "2Wiki k=1 gpt-4o",      1, EC / "2WikiMultihopQA/seal_rag_k_1_model_4o.csv",      "pilotB_2wiki_4o_k1_L5.jsonl"),
 ("T3", "2Wiki k=3 gpt-4o-mini", 3, EC / "2WikiMultihopQA/seal_rag_k_3_model_4o_mini.csv", "2wiki_4o-mini_k3_L5.jsonl"),
 ("T3", "2Wiki k=3 gpt-4o",      3, EC / "2WikiMultihopQA/seal_rag_k_3_model_4o.csv",      "2wiki_4o_k3_L5.jsonl"),
 ("T3", "2Wiki k=5 gpt-4o-mini", 5, EC / "2WikiMultihopQA/seal_rag_k_5_model_4o_mini.csv", "k5_replace_2wiki_4o-mini_L5.jsonl"),
 ("T3", "2Wiki k=5 gpt-4o",      5, EC / "2WikiMultihopQA/seal_rag_k_5_model_4o.csv",      "2wiki_4o_k5_L5.jsonl"),
]
allr = []
for c in CFG: allr += run(*c)
json.dump(allr, open(sys.argv[1], "w"), indent=1)
for r in allr:
    print(f"{r['table']} {r['cfg']:27s} {r['metric']:13s} vs {r['base']:8s} n={r['n']:4d} SEAL {r['seal']:5.1f} other {r['other']:5.1f} diff {r['diff']:+6.1f} p {r['p']:.2g} Holm {r['p_holm']:.2g}")
