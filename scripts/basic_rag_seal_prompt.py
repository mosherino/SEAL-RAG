"""Control: Basic RAG with SEAL-RAG's answer prompt (is SEAL's gain due to its prompt?).

For each question, the answer model gets EXACTLY the passage(s) Basic RAG retrieved in the released
run (taken from its logged outputs, so retrieval is identical). Only the answer prompt changes:
SEAL-RAG's generator prompt (src/modules/agents/generate_answer.py), with the ledger and repair-reasoning
slots empty, as SEAL would see them without any extracted facts. Same model, temperature 0, same judge.
Rows use the same fields as rerun_seal.py, so scripts/evaluate.py can score them.

Usage:
  python scripts/basic_rag_seal_prompt.py --released-csv results/rerun_evidence_cap/thesis_wide/k_1__seal_k_1_model_4_o_mini.csv \
      --basic-exp basic_rag_k_1_model_gpt-4o_mini_v_315-57fe8196 --model gpt-4o-mini --k 1 \
      --out results/rerun_evidence_cap/control_basic_seal_prompt_hotpotqa_4o-mini_k1.jsonl --cost-cap 3
"""
import argparse
import asyncio
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dotenv import load_dotenv  # noqa: E402

from common import REPO, parse_inputs, passage_title, read_csv  # noqa: E402

load_dotenv(REPO / ".env")
sys.path.insert(0, str(REPO))

from langchain_core.documents import Document  # noqa: E402

import judge as judge_mod  # noqa: E402
from rerun_seal import UsageCounter  # noqa: E402
from src.modules.agents.generate_answer import _create_answer_generation_prompt, _format_documents  # noqa: E402
from src.modules.llm_gateway import chat_model  # noqa: E402

SEAL_PROMPT = _create_answer_generation_prompt()
NO_LEDGER = "No curated entities available - relying solely on documents."  # SEAL's own empty-ledger text


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()


async def run_one(q, docs, a, commit, counter, jcounter):
    t0 = time.time()
    llm = chat_model(a.model, temperature=0)
    msgs = SEAL_PROMPT.invoke({"question": q["question"], "repair_reasoning": "None.", "cached_entities": NO_LEDGER,
                               "relevant_documents": _format_documents([Document(page_content=d) for d in docs])})
    ans = (await llm.ainvoke(msgs, config={"callbacks": [counter]})).content
    latency = time.time() - t0
    j = await judge_mod.judge(judge_mod.build_judge(), q["question"], ans or "", q["gold_answer"],
                              config={"callbacks": [jcounter]})
    return {
        "id": q["id"], "question": q["question"], "gold_answer": q["gold_answer"], "gold_titles": q["gold_titles"],
        "response": ans, "evidence_titles": [passage_title(d, q["gold_titles"]) for d in docs], "evidence_size": len(docs),
        "pool_size": len(docs), "repair_loop_count": 0, "ledger_source": "none", "ledger_size": 0, "ledger_outside_E": 0.0,
        "prompt_tokens": counter.prompt_tokens, "completion_tokens": counter.completion_tokens, "cost_usd": counter.cost,
        "n_llm_calls": counter.calls, "latency_s": latency, "models_seen": sorted(counter.models), **j,
        "judge_cost_usd": jcounter.cost, "judge_model_seen": sorted(jcounter.models), "judge_prompt_sha": judge_mod.JUDGE_PROMPT_SHA,
        "config": {"method": "basic_rag_with_seal_prompt", "model": a.model, "k": a.k, "basic_exp": a.basic_exp},
        "commit": commit, "timestamp": datetime.now(timezone.utc).isoformat(), "error": None,
    }


async def main_async(a):
    if git("status", "--porcelain"):
        sys.exit("Working tree is dirty; commit first.")
    commit = git("rev-parse", "HEAD")
    items = []
    for r in read_csv(a.released_csv):
        o = json.loads(r[f"{a.basic_exp}_outputs"]) or {}
        docs = o.get("docs_to_use") or o.get("retrieved_docs_list") or []
        items.append((parse_inputs(r), docs))
    items = items[: a.limit] if a.limit else items
    out = Path(a.out)
    done, spent = set(), 0.0
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            spent += (r.get("cost_usd") or 0) + (r.get("judge_cost_usd") or 0)
            if r.get("error") is None:
                done.add(r["id"])
    todo = [(q, d) for q, d in items if q["id"] not in done]
    print(f"control basic+SEAL-prompt {a.model} k={a.k}: todo {len(todo)} | spent ${spent:.4f} | cap ${a.cost_cap} | commit {commit[:7]}", flush=True)
    sem, lock = asyncio.Semaphore(a.concurrency), asyncio.Lock()
    st = {"spent": spent, "n": 0, "aborted": False}

    async def work(q, docs):
        async with sem:
            if st["aborted"]:
                return
            rec = None
            for attempt in range(3):
                counter, jcounter = UsageCounter(), UsageCounter()
                try:
                    rec = await asyncio.wait_for(run_one(q, docs, a, commit, counter, jcounter), timeout=180)
                    break
                except Exception as e:  # noqa: BLE001
                    rec = {"id": q["id"], "question": q["question"], "commit": commit, "error": f"{type(e).__name__}: {str(e)[:300]}",
                           "cost_usd": counter.cost, "judge_cost_usd": jcounter.cost}
                    await asyncio.sleep(2 ** (attempt + 1))
            async with lock:
                with out.open("a") as f:
                    f.write(json.dumps(rec, default=str) + "\n")
                st["spent"] += (rec.get("cost_usd") or 0) + (rec.get("judge_cost_usd") or 0)
                st["n"] += 1
                if rec.get("error"):
                    print(f"  ERROR {q['id']}: {rec['error']}", flush=True)
                if st["spent"] >= a.cost_cap and not st["aborted"]:
                    st["aborted"] = True
                    print(f"COST CAP REACHED (${st['spent']:.4f})", flush=True)

    await asyncio.gather(*(work(q, d) for q, d in todo))
    print(f"finished: {st['n']} rows, total spent ${st['spent']:.4f}" + (" (ABORTED)" if st["aborted"] else ""), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--released-csv", required=True)
    ap.add_argument("--basic-exp", required=True, help="Basic RAG column prefix in the released CSV")
    ap.add_argument("--model", required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cost-cap", type=float, required=True)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
