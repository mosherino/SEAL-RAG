"""Cost measurement (R1.7, R2.3): Basic RAG, measured with the same counter and conditions as SEAL-RAG.

One dense retrieval of k passages (same Pinecone index / embeddings as all methods), then one answer call
with the Basic RAG prompt (verbatim from src/other_rags/basic_rag.py). Records tokens, LLM calls,
latency (retrieval + generation) and cost per question. Grading is optional (--judge).
Accuracy in the paper stays the released numbers; this run is for the cost table only.

Usage:
  python scripts/measure_basic_rag.py --dataset hotpotqa --model gpt-4o --k 1 \
      --out results/rerun_evidence_cap/cost_basic_rag_hotpotqa_4o_k1.jsonl --cost-cap 2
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

from common import PINECONE_INDEX, RELEASED, RELEASED_CSV, REPO, parse_inputs, read_csv  # noqa: E402

load_dotenv(REPO / ".env")
sys.path.insert(0, str(REPO))

from langchain_pinecone import PineconeVectorStore  # noqa: E402

import judge as judge_mod  # noqa: E402
from distractor_test import PROMPT as BASIC_RAG_PROMPT  # noqa: E402
from rerun_seal import UsageCounter  # noqa: E402
from src.modules.llm_gateway import chat_model, embeddings as gateway_embeddings  # noqa: E402


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()


def title(d):
    return ((d.metadata or {}).get("title") or (d.page_content or "").split(":", 1)[0]).strip()


async def run_one(vs, q, a, commit, counter, jcounter):
    t0 = time.time()
    docs = await asyncio.to_thread(vs.similarity_search, q["question"], k=a.k)
    t_ret = time.time() - t0
    msgs = BASIC_RAG_PROMPT.invoke({"question": q["question"], "context": "\n\n".join(d.page_content for d in docs)})
    ans = (await chat_model(a.model, temperature=0).ainvoke(msgs, config={"callbacks": [counter]})).content
    latency = time.time() - t0
    rec = {
        "id": q["id"], "question": q["question"], "gold_answer": q["gold_answer"], "gold_titles": q["gold_titles"],
        "response": ans, "evidence_titles": [title(d) for d in docs], "evidence_size": len(docs),
        "prompt_tokens": counter.prompt_tokens, "completion_tokens": counter.completion_tokens,
        "cost_usd": counter.cost, "n_llm_calls": counter.calls, "latency_s": latency, "retrieval_s": t_ret,
        "models_seen": sorted(counter.models),
        "config": {"dataset": a.dataset, "model": a.model, "k": a.k, "method": "basic_rag_cost",
                   "pinecone_index": PINECONE_INDEX[a.dataset], "concurrency": a.concurrency},
        "commit": commit, "timestamp": datetime.now(timezone.utc).isoformat(), "error": None,
    }
    if a.judge:
        j = await judge_mod.judge(judge_mod.build_judge(), q["question"], ans or "", q["gold_answer"],
                                  config={"callbacks": [jcounter]})
        rec.update(**j, judge_cost_usd=jcounter.cost, judge_prompt_sha=judge_mod.JUDGE_PROMPT_SHA)
    return rec


async def main_async(a):
    if git("status", "--porcelain"):
        sys.exit("Working tree is dirty; commit first.")
    commit = git("rev-parse", "HEAD")
    qs = [parse_inputs(r) for r in read_csv(RELEASED / RELEASED_CSV[(a.dataset, a.model, a.k)])]
    qs = qs[: a.limit] if a.limit else qs
    out = Path(a.out)
    done, spent = set(), 0.0
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            spent += (r.get("cost_usd") or 0) + (r.get("judge_cost_usd") or 0)
            if r.get("error") is None:
                done.add(r["id"])
    todo = [q for q in qs if q["id"] not in done]
    print(f"basic rag cost {a.dataset}/{a.model}/k={a.k}: todo {len(todo)} | spent ${spent:.4f} | "
          f"cap ${a.cost_cap} | judge {a.judge} | commit {commit[:7]}", flush=True)
    vs = PineconeVectorStore(index_name=PINECONE_INDEX[a.dataset], embedding=gateway_embeddings("text-embedding-3-small"))
    sem, lock = asyncio.Semaphore(a.concurrency), asyncio.Lock()
    st = {"spent": spent, "n": 0, "aborted": False}

    async def work(q):
        async with sem:
            if st["aborted"]:
                return
            rec = None
            for attempt in range(3):
                counter, jcounter = UsageCounter(), UsageCounter()
                try:
                    rec = await asyncio.wait_for(run_one(vs, q, a, commit, counter, jcounter), timeout=180)
                    break
                except Exception as e:  # noqa: BLE001
                    rec = {"id": q["id"], "question": q["question"], "commit": commit,
                           "error": f"{type(e).__name__}: {str(e)[:300]}", "cost_usd": counter.cost,
                           "judge_cost_usd": jcounter.cost}
                    await asyncio.sleep(2 ** (attempt + 1))
            async with lock:
                with out.open("a") as f:
                    f.write(json.dumps(rec, default=str) + "\n")
                st["spent"] += (rec.get("cost_usd") or 0) + (rec.get("judge_cost_usd") or 0)
                st["n"] += 1
                if st["n"] % 250 == 0:
                    print(f"  {st['n']}/{len(todo)} spent ${st['spent']:.4f}", flush=True)
                if rec.get("error"):
                    print(f"  ERROR {q['id']}: {rec['error']}", flush=True)
                if st["spent"] >= a.cost_cap and not st["aborted"]:
                    st["aborted"] = True
                    print(f"COST CAP REACHED (${st['spent']:.4f})", flush=True)

    await asyncio.gather(*(work(q) for q in todo))
    print(f"finished: {st['n']} rows, total spent ${st['spent']:.4f}" + (" (ABORTED)" if st["aborted"] else ""), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=["2wiki", "hotpotqa"], required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--judge", action="store_true", help="also grade answers with the gpt-4o judge")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cost-cap", type=float, required=True)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
