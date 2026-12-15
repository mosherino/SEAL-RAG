"""Table 4: paired t-tests (SEAL vs each Adaptive-k variant) for set precision, P@k, recall; Holm across the two variants per model and metric. No API calls."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RELEASED, REPO, evidence_metrics, experiments, parse_inputs, passage_title, read_csv
from scipy.stats import ttest_rel
from statsmodels.stats.multitest import multipletests
import numpy as np
R = REPO / "results" / "rerun_evidence_cap"
CONFIGS = [("gpt-4o-mini", "seal_rag_4o_mini.csv", "k5_replace_2wiki_4o-mini_L5.jsonl"),
           ("gpt-4o", "seal_rag_4o.csv", "2wiki_4o_k5_L5.jsonl")]

for model, afile, sf in CONFIGS:
    rows = read_csv(RELEASED / "experiment_comparison/2WikiMultihopQA/adaptive_k_vs_seal_rag" / afile)
    seal = {json.loads(l)["id"]: json.loads(l) for l in (R / sf).read_text().splitlines()}
    sev = {i: evidence_metrics(r["evidence_titles"], r["gold_titles"], 5) for i, r in seal.items() if r.get("error") is None}
    for metric in ["set_precision", "p_at_k", "recall"]:
        res = []
        for exp in [e for e in experiments(rows[0]) if e.startswith("adaptive")]:
            name = "Buffer" if "with_buffer" in exp else "No Buffer"
            a, b = [], []
            for r in rows:
                q = parse_inputs(r)
                if q["id"] not in sev: continue
                docs = (json.loads(r[f"{exp}_outputs"]) or {}).get("docs_to_use") or []
                ev = evidence_metrics([passage_title(d, q["gold_titles"]) for d in docs], q["gold_titles"], 5)
                a.append(sev[q["id"]][metric]); b.append(ev[metric])
            a, b = np.array(a), np.array(b); d = a - b
            t = ttest_rel(a, b)
            res.append((name, len(a), 100*a.mean(), 100*b.mean(), 100*d.mean(), t.pvalue, d.mean()/d.std(ddof=1)))
        padj = multipletests([x[5] for x in res], method="holm")[1]
        for (name, n, sa, sb, dd, p, dz), pa in zip(res, padj):
            print(f"{model:12s} {metric:15s} SEAL vs {name:9s} n={n} SEAL {sa:5.1f} other {sb:5.1f} diff {dd:+6.1f}  p raw {p:.2g}  Holm {pa:.2g}  dz {dz:+.2f}")
