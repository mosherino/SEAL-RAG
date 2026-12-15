"""Reranking baseline (R2.3, R1.7): retrieve a larger pool, LLM-rerank down to k, answer (about 1/9 of SEAL-RAG's tokens; paper Table 10).

  1. One dense retrieval of POOL=20 passages (same Pinecone index / embeddings as all methods).
  2. One listwise LLM rerank call (structured output): pick the k most useful passages, best first.
  3. Answer with the Basic RAG prompt (verbatim from src/other_rags/basic_rag.py).
  4. Judge with the same gpt-4o judge.
Rows use the same fields as rerun_seal.py, so scripts/evaluate.py can score them.

Usage:
  python scripts/rerank_baseline.py --dataset 2wiki --model gpt-4o-mini --k 1 \
      --out results/rerun_evidence_cap/rerank20_2wiki_4o-mini_k1.jsonl --cost-cap 1.5
"""
import argparse
import asyncio
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dotenv import load_dotenv  # noqa: E402

from common import PINECONE_INDEX, RELEASED, RELEASED_CSV, REPO, parse_inputs, read_csv  # noqa: E402

load_dotenv(REPO / ".env")

from langchain_core.prompts import ChatPromptTemplate  # noqa: E402
sys.path.insert(0, str(REPO))
from src.modules.llm_gateway import chat_model, embeddings as gateway_embeddings  # noqa: E402
from langchain_pinecone import PineconeVectorStore  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

import judge as judge_mod  # noqa: E402
from distractor_test import PROMPT as BASIC_RAG_PROMPT  # noqa: E402
from rerun_seal import UsageCounter  # noqa: E402

POOL = 20


class RerankOutput(BaseModel):
    passages_to_keep: List[int] = Field(default_factory=list,
                                        description="1-based passage indices, most useful first")


RERANK_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a passage reranker for multi-hop question answering."),
    ("human", """QUESTION:
{question}

PASSAGES (indexed):
{passages}

Select AT MOST {k} passages that together best support answering the question.
Multi-hop questions may need a bridge passage (an intermediate entity) and the passage containing the final answer.
Return passages_to_keep: [indices], most useful first, at most {k}."""),
])


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()


def title(d):
    return ((d.metadata or {}).get("title") or (d.page_content or "").split(":", 1)[0]).strip()


async def run_one(vs, q, a, commit, counter, jcounter):
    t0 = time.time()
    pool = await asyncio.to_thread(vs.similarity_search, q["question"], k=POOL)
    llm = chat_model(a.model, temperature=0)
    listing = "\n\n".join(f"[{i}] {d.page_content[:1500]}" for i, d in enumerate(pool, 1))
    rr = await (RERANK_PROMPT | llm.with_structured_output(RerankOutput)).ainvoke(
        {"question": q["question"], "passages": listing, "k": a.k}, config={"callbacks": [counter]})
    keep, seen = [], set()
    for i in rr.passages_to_keep or []:
        if 1 <= i <= len(pool) and i not in seen:
            seen.add(i)
            keep.append(pool[i - 1])
    keep = keep[: a.k] or pool[:1]  # fallback: top retrieved passage
    msgs = BASIC_RAG_PROMPT.invoke({"question": q["question"], "context": "\n\n".join(d.page_content for d in keep)})
    ans = (await llm.ainvoke(msgs, config={"callbacks": [counter]})).content
    latency = time.time() - t0
    j = await judge_mod.judge(judge_mod.build_judge(), q["question"], ans or "", q["gold_answer"],
                              config={"callbacks": [jcounter]})
    return {
        "id": q["id"], "question": q["question"], "gold_answer": q["gold_answer"], "gold_titles": q["gold_titles"],
        "response": ans, "evidence_titles": [title(d) for d in keep], "evidence_size": len(keep),
        "pool_size": len(pool), "pool_titles": [title(d) for d in pool], "reranker_raw": rr.passages_to_keep,
        "repair_loop_count": 0, "ledger_source": "none", "ledger_size": 0, "ledger_outside_E": 0.0,
        "prompt_tokens": counter.prompt_tokens, "completion_tokens": counter.completion_tokens,
        "cost_usd": counter.cost, "n_llm_calls": counter.calls, "latency_s": latency,
        "models_seen": sorted(counter.models), **j, "judge_cost_usd": jcounter.cost,
        "judge_model_seen": sorted(jcounter.models), "judge_prompt_sha": judge_mod.JUDGE_PROMPT_SHA,
        "config": {"dataset": a.dataset, "model": a.model, "k": a.k, "pool": POOL, "method": "rerank_baseline",
                   "pinecone_index": PINECONE_INDEX[a.dataset]},
        "commit": commit, "timestamp": datetime.now(timezone.utc).isoformat(), "error": None,
    }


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
    print(f"rerank baseline {a.dataset}/{a.model}/k={a.k} pool={POOL}: todo {len(todo)} | spent ${spent:.4f} | "
          f"cap ${a.cost_cap} | commit {commit[:7]}", flush=True)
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
    ap.add_argument("--out", required=True)
    ap.add_argument("--cost-cap", type=float, required=True)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
