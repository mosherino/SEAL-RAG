"""Controlled distractor test (R1.4 / R2): does adding passages hurt the reader?

For each question: all gold passages (exact indexed text, fetched from Pinecone by title)
+ N hard distractors (top-ranked NON-gold passages retrieved for the question, nested: the
N=4 set contains the N=2 set). Passage order is shuffled with a fixed seed per (question, N),
identical for every reader. Reader prompt = Basic RAG prompt (extracted verbatim from
src/other_rags/basic_rag.py); context = passages joined by blank lines, as in Basic RAG.
Readers: gpt-4o, gpt-4o-mini (OpenAI, temperature 0), gemma3:4b (local Ollama, temperature 0).
Judge: the same gpt-4o judge as all reruns.

Usage:
  python scripts/distractor_test.py --limit 10 --out results/rerun_evidence_cap/distractor_smoke.jsonl --cost-cap 1
  python scripts/distractor_test.py --out results/rerun_evidence_cap/distractor_2wiki.jsonl --cost-cap 12
"""
import argparse
import asyncio
import json
import random
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dotenv import load_dotenv  # noqa: E402

from common import RELEASED, RELEASED_CSV, REPO, norm, parse_inputs, read_csv  # noqa: E402

load_dotenv(REPO / ".env")

import httpx  # noqa: E402
from langchain_core.prompts import ChatPromptTemplate  # noqa: E402
sys.path.insert(0, str(REPO))
from src.modules.llm_gateway import chat_model, embeddings as gateway_embeddings  # noqa: E402
from langchain_pinecone import PineconeVectorStore  # noqa: E402

import judge as judge_mod  # noqa: E402
from rerun_seal import UsageCounter  # noqa: E402

SEED = 20250101
NS = [0, 2, 4, 8, 16]
READERS = ["gpt-4o", "gpt-4o-mini", "gemma3:4b"]
INDEX = "seal-2wiki-v1"


def load_basic_rag_prompt():
    src = (REPO / "src/other_rags/basic_rag.py").read_text()
    m = re.search(r"prompt = ChatPromptTemplate\.from_messages\(\[.*?\n\]\)\n", src, flags=re.S)
    ns = {"ChatPromptTemplate": ChatPromptTemplate}
    exec(m.group(0), ns)  # noqa: S102 - the repo's own prompt definition
    return ns["prompt"]


PROMPT = load_basic_rag_prompt()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()


def build_passages(qs, cache_path):
    """Gold passages (by title filter) + 16 hard distractors per question. Cached to disk."""
    out = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    todo = [q for q in qs if q["id"] not in out]
    if not todo:
        return out
    vs = PineconeVectorStore(index_name=INDEX, embedding=gateway_embeddings("text-embedding-3-small"))
    for q in todo:
        gold, missing = [], []
        for t in q["gold_titles"]:
            hits = vs.similarity_search(q["question"], k=1, filter={"title": {"$eq": t}})
            if hits:
                gold.append({"title": t, "text": hits[0].page_content})
            else:
                missing.append(t)
        gset = {norm(t) for t in q["gold_titles"]}
        cands = vs.similarity_search(q["question"], k=40)
        distr, seen = [], set()
        for d in cands:
            t = (d.metadata or {}).get("title", "")
            if norm(t) in gset or norm(t) in seen:
                continue
            seen.add(norm(t))
            distr.append({"title": t, "text": d.page_content})
            if len(distr) == max(NS):
                break
        out[q["id"]] = {"gold": gold, "missing_gold": missing, "distractors": distr}
    cache_path.write_text(json.dumps(out))
    return out


def context_for(qid, N, p):
    items = p["gold"] + p["distractors"][:N]
    order = list(range(len(items)))
    random.Random(f"{SEED}-{qid}-{N}").shuffle(order)
    items = [items[i] for i in order]
    return items, "\n\n".join(it["text"] for it in items)


async def ask_openai(model, messages, counter):
    llm = chat_model(model, temperature=0)
    r = await llm.ainvoke(messages, config={"callbacks": [counter]})
    return r.content


async def ask_ollama(model, messages, client):
    role = {"human": "user", "ai": "assistant", "system": "system"}
    payload = {"model": model, "stream": False,
               "messages": [{"role": role.get(m.type, "user"), "content": m.content} for m in messages],
               "options": {"temperature": 0, "seed": SEED, "num_ctx": 16384}}
    r = await client.post("http://localhost:11434/api/chat", json=payload, timeout=600)
    r.raise_for_status()
    j = r.json()
    return j["message"]["content"], j.get("prompt_eval_count"), j.get("eval_count")


async def main_async(a):
    if git("status", "--porcelain"):
        sys.exit("Working tree is dirty; commit first.")
    commit = git("rev-parse", "HEAD")
    qs = [parse_inputs(r) for r in read_csv(RELEASED / RELEASED_CSV[("2wiki", "gpt-4o-mini", 1)])]
    qs = qs[: a.limit] if a.limit else qs
    out = Path(a.out)
    passages = build_passages(qs, out.parent / "distractor_passages_2wiki.json")

    done, spent = set(), 0.0
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            spent += (r.get("reader_cost_usd") or 0) + (r.get("judge_cost_usd") or 0)
            if r.get("error") is None:
                done.add((r["id"], r["reader"], r["n_distractors"]))
    jobs = [(q, m, N) for m in READERS for q in qs for N in NS if (q["id"], m, N) not in done]
    print(f"{len(qs)} questions x {len(READERS)} readers x {len(NS)} conditions | todo {len(jobs)} | "
          f"spent ${spent:.4f} | cap ${a.cost_cap} | commit {commit[:7]}", flush=True)

    judge_chain = judge_mod.build_judge()
    sem_api, sem_local = asyncio.Semaphore(a.concurrency), asyncio.Semaphore(1)
    state = {"spent": spent, "n": 0, "aborted": False}
    lock = asyncio.Lock()
    client = httpx.AsyncClient()

    async def work(q, model, N):
        local = model.startswith("gemma")
        async with (sem_local if local else sem_api):
            if state["aborted"]:
                return
            p = passages[q["id"]]
            items, ctx = context_for(q["id"], N, p)
            messages = PROMPT.invoke({"question": q["question"], "context": ctx}).to_messages()
            rc, jc = UsageCounter(), UsageCounter()
            rec = {"id": q["id"], "question": q["question"], "gold_answer": q["gold_answer"], "reader": model,
                   "n_distractors": N, "n_gold": len(p["gold"]), "missing_gold": p["missing_gold"],
                   "passage_titles": [it["title"] for it in items], "commit": commit,
                   "timestamp": datetime.now(timezone.utc).isoformat(), "error": None}
            t0 = time.time()
            for attempt in range(3):
                try:
                    if local:
                        resp, pin, pout = await ask_ollama(model, messages, client)
                        rec.update(reader_prompt_tokens=pin, reader_completion_tokens=pout, reader_cost_usd=0.0)
                    else:
                        resp = await ask_openai(model, messages, rc)
                        rec.update(reader_prompt_tokens=rc.prompt_tokens, reader_completion_tokens=rc.completion_tokens,
                                   reader_cost_usd=rc.cost, reader_model_seen=sorted(rc.models))
                    rec["response"] = resp
                    rec["latency_s"] = time.time() - t0
                    rec.update(await judge_mod.judge(judge_chain, q["question"], resp or "", q["gold_answer"],
                                                     config={"callbacks": [jc]}))
                    rec["judge_cost_usd"] = jc.cost
                    rec["error"] = None
                    break
                except Exception as e:  # noqa: BLE001
                    rec["error"] = f"{type(e).__name__}: {str(e)[:300]}"
                    await asyncio.sleep(2 ** (attempt + 1))
            async with lock:
                with out.open("a") as f:
                    f.write(json.dumps(rec, default=str) + "\n")
                state["spent"] += (rec.get("reader_cost_usd") or 0) + (rec.get("judge_cost_usd") or 0)
                state["n"] += 1
                if state["n"] % 100 == 0 or rec["error"]:
                    print(f"  {state['n']}/{len(jobs)} spent ${state['spent']:.4f}"
                          + (f" ERROR {model} {q['id']} N={N}: {rec['error']}" if rec["error"] else ""), flush=True)
                if state["spent"] >= a.cost_cap and not state["aborted"]:
                    state["aborted"] = True
                    print(f"COST CAP REACHED (${state['spent']:.4f})", flush=True)

    await asyncio.gather(*(work(*j) for j in jobs))
    await client.aclose()
    print(f"finished: {state['n']} rows, total spent ${state['spent']:.4f}"
          + (" (ABORTED at cost cap)" if state["aborted"] else ""), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cost-cap", type=float, required=True)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
