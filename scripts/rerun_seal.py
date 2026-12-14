"""Rerun SEAL-RAG (evidence cap |E| <= k) on the exact questions of a released config.

Usage:
  python scripts/rerun_seal.py --dataset 2wiki --model gpt-4o-mini --k 1 --loop-budget 5 \
      --limit 10 --out results/rerun_evidence_cap/2wiki_4o-mini_k1_L5.jsonl --cost-cap 0.25

- Questions come from the released CSV for (dataset, model, k), or --questions-csv.
- One JSON line per question; resumable (IDs already written are skipped).
- Running cost (SEAL + judge) aborts the run at --cost-cap.
- Refuses to run on a dirty working tree; every row records the commit hash.
"""
import argparse
import asyncio
import json
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv  # noqa: E402

from common import PINECONE_INDEX, RELEASED, RELEASED_CSV, REPO, norm, parse_inputs, read_csv  # noqa: E402

load_dotenv(REPO / ".env")

from langchain_core.callbacks import BaseCallbackHandler  # noqa: E402

import judge as judge_mod  # noqa: E402
from src.modules.configuration import Configuration  # noqa: E402
from src.workflow_manager import build_seal_rag_graph  # noqa: E402

# USD per 1M tokens (input, output), OpenAI standard tier. Cached-input discounts ignored (conservative).
PRICES = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1": (2.00, 8.00),
    "gemma3": (0.0, 0.0),  # local Ollama
}


def price_for(model_name: str):
    name = (model_name or "").lower().removeprefix("openai/")
    for key in sorted(PRICES, key=len, reverse=True):
        if name.startswith(key):
            return PRICES[key]
    raise KeyError(f"no price for model {model_name!r}")


class UsageCounter(BaseCallbackHandler):
    """Counts LLM calls, tokens and $ (thread-safe; one instance per question attempt)."""

    def __init__(self):
        self.lock = threading.Lock()
        self.calls = self.prompt_tokens = self.completion_tokens = 0
        self.cost = 0.0
        self.models = set()

    def on_llm_end(self, response, **kwargs):
        for gens in response.generations:
            for g in gens:
                msg = getattr(g, "message", None)
                um = getattr(msg, "usage_metadata", None) or {}
                model = (getattr(msg, "response_metadata", None) or {}).get("model_name", "")
                pi, po = um.get("input_tokens", 0), um.get("output_tokens", 0)
                cin, cout = price_for(model) if model else (0.0, 0.0)
                with self.lock:
                    self.calls += 1
                    self.prompt_tokens += pi
                    self.completion_tokens += po
                    self.cost += (pi * cin + po * cout) / 1e6
                    if model:
                        self.models.add(model)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()


def title(doc):
    return ((doc.metadata or {}).get("title") or (doc.page_content or "").split(":", 1)[0]).strip()


def summarize_update(node, upd):
    """Compact, JSON-safe record of one graph step (for the per-stage evidence trace)."""
    if not isinstance(upd, dict):
        return {"node": node}
    rec = {"node": node}
    if "documents_new" in upd:
        rec["new_titles"] = [title(d) for d in upd.get("documents_new") or []]
        rec["pool_titles"] = [title(d) for d in upd.get("documents") or []]
    if "repair_decision" in upd and upd["repair_decision"] is not None:
        rd = upd["repair_decision"]
        rec["can_answer"] = getattr(rd, "can_answer_original_query", None)
    if "micro_query" in upd:
        rec["micro_query"] = upd.get("micro_query")
        rec["loop_count"] = upd.get("repair_loop_count")
    if "relevance_documents" in upd:
        rec["ranker_selected_titles"] = [title(d) for d in upd.get("relevance_documents") or []]
    if "generator_documents" in upd:
        rec["generator_titles"] = [title(d) for d in upd.get("generator_documents") or []]
    if "cached_entities" in upd:
        rec["n_new_entities"] = len(upd.get("cached_entities") or [])
    return rec


async def append_answer_from_state(final, configurable, callbacks):
    """Second answer from the SAME final controller state, with the whole pool (append instead of replace).

    The controller is not rerun, so retrieval, micro-queries, ledger and repair reasoning are identical
    to the replace answer; only the passages handed to the generator differ.
    """
    from langchain_core.runnables import RunnableLambda
    from src.modules.agents.generate_answer import generate_agent
    cfg = {"configurable": {**configurable, "ablation_append_pool": True}, "callbacks": callbacks}
    # Run as a Runnable (as inside the graph) so the generator's LLM call reaches the usage counter.
    return await RunnableLambda(generate_agent).ainvoke(final, cfg)


async def run_one(graph, judge_chain, q, args, commit, counter, jcounter):
    cfg = {
        "configurable": {
            "model": f"openai:{args.model}",
            "retriever_k": args.k,
            "repair_loop_limit": args.loop_budget,
            "pinecone_index_name": PINECONE_INDEX[args.dataset],
            **({f"ablation_{args.ablation}": True} if args.ablation != "none" else {}),
            **({"generator_model": args.generator_model} if args.generator_model else {}),
        },
        "recursion_limit": 100,  # as in experiment.ipynb
        "callbacks": [counter],
    }
    t0 = time.time()
    trace, final = [], None
    async for mode, chunk in graph.astream({"user_query": q["question"]}, config=cfg, stream_mode=["updates", "values"]):
        if mode == "updates":
            for node, upd in chunk.items():
                trace.append(summarize_update(node, upd))
        else:
            final = chunk
    latency = time.time() - t0

    gen_docs = final.get("generator_documents") or final.get("relevance_documents") or []
    evidence_titles = [title(d) for d in gen_docs]
    ev_norm = {norm(t) for t in evidence_titles}
    rel_ents = final.get("relevance_entities") or []
    ledger = rel_ents or (final.get("cached_entities") or [])  # what generate_answer actually received
    ledger_src = [getattr(e, "source_doc_title", None) for e in ledger]
    outside = [s for s in ledger_src if norm(s or "") not in ev_norm]
    rd = final.get("repair_decision")

    seal_cost, seal_calls = counter.cost, counter.calls
    j = await judge_mod.judge(judge_chain, q["question"], final.get("final_answer") or "", q["gold_answer"],
                              config={"callbacks": [jcounter]})
    append = {}
    if args.paired_append:
        acounter = UsageCounter()
        out = await append_answer_from_state(final, cfg["configurable"], [acounter])
        a_docs = out.get("generator_documents") or []
        ja = await judge_mod.judge(judge_chain, q["question"], out.get("final_answer") or "", q["gold_answer"],
                                   config={"callbacks": [jcounter]})
        append = {"append": {
            "response": out.get("final_answer"),
            "evidence_titles": [title(d) for d in a_docs], "evidence_size": len(a_docs),
            **ja,
            "gen_prompt_tokens": acounter.prompt_tokens, "gen_completion_tokens": acounter.completion_tokens,
            "gen_calls": acounter.calls, "gen_models_seen": sorted(acounter.models),
        }, "append_cost_usd": acounter.cost}
    return {
        "id": q["id"], "question": q["question"], "gold_answer": q["gold_answer"], "gold_titles": q["gold_titles"],
        "response": final.get("final_answer"),
        "evidence_titles": evidence_titles, "evidence_size": len(gen_docs),
        "pool_size": len(final.get("documents") or []),
        "pool_titles": [title(d) for d in final.get("documents") or []],
        "repair_loop_count": final.get("repair_loop_count") or 0,
        "repair_decision": {"can_answer": getattr(rd, "can_answer_original_query", None),
                            "reasoning": getattr(rd, "reasoning", None)} if rd else None,
        "micro_query_history": final.get("micro_query_history") or [],
        "ledger_source": "relevance_entities" if rel_ents else "cached_entities",
        "ledger_size": len(ledger),
        "relevance_entity_source_titles": ledger_src,
        "ledger_outside_E": (len(outside) / len(ledger)) if ledger else 0.0,
        "trace": trace,
        "prompt_tokens": counter.prompt_tokens, "completion_tokens": counter.completion_tokens,
        "cost_usd": seal_cost, "n_llm_calls": seal_calls, "latency_s": latency,
        "models_seen": sorted(counter.models),
        **j, "judge_cost_usd": jcounter.cost, "judge_model_seen": sorted(jcounter.models),
        "judge_prompt_sha": judge_mod.JUDGE_PROMPT_SHA,
        "config": {"dataset": args.dataset, "model": args.model, "k": args.k, "L": args.loop_budget,
                   "pinecone_index": PINECONE_INDEX[args.dataset], "ablation": args.ablation, "generator_model": args.generator_model,
                   "paired_append": args.paired_append},
        "commit": commit, "timestamp": datetime.now(timezone.utc).isoformat(), "error": None,
        **append,
    }


def load_questions(args):
    path = Path(args.questions_csv).resolve() if args.questions_csv else RELEASED / RELEASED_CSV[(args.dataset, args.model, args.k)]
    qs = [parse_inputs(r) for r in read_csv(path)]
    return (qs[: args.limit] if args.limit else qs), path


async def main_async(args):
    if git("status", "--porcelain"):
        sys.exit("Working tree is dirty; commit first (every row must record a clean commit).")
    commit = git("rev-parse", "HEAD")

    qs, src = load_questions(args)
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    done, spent = set(), 0.0
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            spent += ((r.get("cost_usd") or 0) + (r.get("judge_cost_usd") or 0) + (r.get("failed_attempt_cost_usd") or 0)
                      + (r.get("append_cost_usd") or 0))
            if r.get("error") is None:
                done.add(r["id"])
    todo = [q for q in qs if q["id"] not in done]
    print(f"questions from {src.relative_to(REPO)}: {len(qs)} | done {len(done)} | todo {len(todo)} | "
          f"spent so far ${spent:.4f} | cap ${args.cost_cap:.2f} | commit {commit[:7]}", flush=True)

    graph = build_seal_rag_graph()
    judge_chain = judge_mod.build_judge()
    sem = asyncio.Semaphore(args.concurrency)
    state = {"spent": spent, "aborted": False, "n": 0}
    lock = asyncio.Lock()

    async def worker(q):
        async with sem:
            if state["aborted"]:
                return
            failed_cost, err = 0.0, None
            for attempt in range(args.retries + 1):
                counter, jcounter = UsageCounter(), UsageCounter()
                try:
                    rec = await asyncio.wait_for(run_one(graph, judge_chain, q, args, commit, counter, jcounter),
                                                 timeout=args.timeout)
                    rec["attempts"] = attempt + 1
                    rec["failed_attempt_cost_usd"] = failed_cost
                    break
                except Exception as e:  # noqa: BLE001
                    err = f"{type(e).__name__}: {str(e)[:300]}"
                    failed_cost += counter.cost + jcounter.cost
                    if attempt < args.retries:
                        await asyncio.sleep(2 ** (attempt + 1))
            else:
                rec = {"id": q["id"], "question": q["question"], "error": err, "attempts": args.retries + 1,
                       "commit": commit, "timestamp": datetime.now(timezone.utc).isoformat(),
                       "failed_attempt_cost_usd": failed_cost}
            async with lock:
                with out.open("a") as f:
                    f.write(json.dumps(rec, default=str) + "\n")
                state["spent"] += ((rec.get("cost_usd") or 0) + (rec.get("judge_cost_usd") or 0)
                                   + (rec.get("failed_attempt_cost_usd") or 0) + (rec.get("append_cost_usd") or 0))
                state["n"] += 1
                if state["n"] % 10 == 0 or rec.get("error"):
                    print(f"  {state['n']}/{len(todo)} spent ${state['spent']:.4f}"
                          + (f" ERROR {q['id']}: {rec['error']}" if rec.get("error") else ""), flush=True)
                if state["spent"] >= args.cost_cap and not state["aborted"]:
                    state["aborted"] = True
                    print(f"COST CAP REACHED (${state['spent']:.4f} >= ${args.cost_cap}); stopping.", flush=True)

    await asyncio.gather(*(worker(q) for q in todo))
    print(f"finished: wrote {state['n']} rows, total spent ${state['spent']:.4f}"
          + (" (ABORTED at cost cap)" if state["aborted"] else ""), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=["2wiki", "hotpotqa"], required=True)
    ap.add_argument("--model", choices=list(PRICES), required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--loop-budget", type=int, required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--questions-csv", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cost-cap", type=float, required=True)
    ap.add_argument("--generator-model", default=None, help="e.g. ollama:gemma3:4b (answer generator only)")
    ap.add_argument("--ablation", choices=["none", "no_ledger", "append_pool", "no_gate"], default="none")
    ap.add_argument("--paired-append", action="store_true",
                    help="after each SEAL run, also answer from the SAME final state with the whole pool (append)")
    args = ap.parse_args()
    if args.paired_append and args.ablation != "none":
        sys.exit("--paired-append needs --ablation none (the replace answer must be the unchanged method)")
    Configuration(model=f"openai:{args.model}", retriever_k=args.k, repair_loop_limit=args.loop_budget,
                  pinecone_index_name=PINECONE_INDEX[args.dataset])  # validate config early
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
