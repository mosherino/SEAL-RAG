"""
End-to-end check of the evidence cap |E| <= k.

Runs the real SEAL-RAG LangGraph graph (all real nodes, routing, state merging)
with the LLM and the retriever replaced by deterministic fakes, so no API keys
or Pinecone index are needed.

The fakes are adversarial on purpose:
  - the sufficiency gate always says "no"  -> the loop runs the full budget L
  - every retrieval returns k NEW documents -> the pool grows to k * (L + 1)
  - the ranker keeps EVERY entity and ranks the docs found by the repair loop first
So if anything can push more than k documents into the generator, this will.
"""
import asyncio
import re
import pytest
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from src.modules.configuration import Configuration
from src.states import SimpleTriplet
from src.workflow_manager import build_seal_rag_graph

GENERATOR_CALLS = []  # documents the generator actually received, per run
RANKER_MODE = {"mode": "adversarial"}


class FakeRetriever:
    def __init__(self, k):
        self.k, self.n = k, 0

    async def ainvoke(self, query):
        docs = []
        for _ in range(self.k):
            self.n += 1
            t = f"Doc-{self.n}"
            docs.append(Document(page_content=f"{t}: {t}-S is linked to {t}-O.",
                                 metadata={"title": t}))
        return docs


def _structured(schema):
    name = schema.__name__

    def run(prompt_value):
        text = prompt_value.to_string()
        if name == "RepairDecisionOutput":
            return schema(can_answer_original_query="no", reasoning="gap remains")
        if name == "MicroQueryOutput":
            return schema(micro_query="micro query")
        if name == "EntityTripletList":
            title = re.search(r"--- (Doc-\d+) ---", text).group(1)
            return schema(triplets=[SimpleTriplet(
                subject=f"{title}-S", subject_type="OTHER", relation="linked_to",
                object=f"{title}-O", object_type="OTHER", source_doc_title=title)])
        if name == "RelevanceScoringOutput":
            n_ent = len(re.findall(r"^\[\d+\] \[", text, flags=re.M))
            n_doc = len(re.findall(r"^\[\d+\] Doc-", text, flags=re.M))
            mode = RANKER_MODE["mode"]
            kw = {"entities_to_keep": list(range(1, n_ent + 1))}  # keep everything
            docs = list(range(n_doc, 0, -1))                       # newest docs first
            if mode == "no_docs":        kw, docs = kw, []
            if mode == "nothing":        kw, docs = {"entities_to_keep": []}, []
            if mode == "garbage":        kw, docs = {"entities_to_keep": [0, -3, 999]}, [0, -1, 999]
            if mode == "duplicates":     docs = [n_doc] * 5 + [n_doc - 1] * 5
            if "documents_to_keep" in schema.model_fields:          # fixed ranker only
                kw["documents_to_keep"] = docs
            return schema(**kw)
        raise AssertionError(f"unexpected schema {name}")

    return RunnableLambda(run)


class FakeLLM(RunnableLambda):
    def __init__(self):
        def generate(prompt_value):
            text = prompt_value.to_string()
            GENERATOR_CALLS.append(re.findall(r"\[Doc \d+\]: (Doc-\d+)", text))
            return AIMessage(content="answer")
        super().__init__(generate)

    def with_structured_output(self, schema):
        return _structured(schema)


def run_graph(k, L, monkeypatch):
    retriever = FakeRetriever(k)
    monkeypatch.setattr(Configuration, "build_llm", lambda self: FakeLLM())
    monkeypatch.setattr(Configuration, "build_extraction_llm", lambda self: FakeLLM())
    monkeypatch.setattr(Configuration, "build_retriever", lambda self: retriever)
    GENERATOR_CALLS.clear()
    graph = build_seal_rag_graph()
    result = asyncio.run(graph.ainvoke(
        {"user_query": "Who is linked to whom?"},
        config={"configurable": {"retriever_k": k, "repair_loop_limit": L}},
    ))
    # exactly what experiment.ipynb logs as docs_to_use / scores for precision & recall
    logged = result.get("relevance_documents") or result.get("documents", [])
    return result, logged, GENERATOR_CALLS[-1]


@pytest.mark.parametrize("k", [1, 3, 5])
@pytest.mark.parametrize("L", [0, 1, 3, 5])
def test_evidence_never_exceeds_k(k, L, monkeypatch):
    result, logged, generator_docs = run_graph(k, L, monkeypatch)
    pool = len(result["documents"])
    assert len(generator_docs) <= k, f"generator saw {len(generator_docs)} docs (k={k}, pool={pool})"
    assert len(logged) <= k, f"logged evidence has {len(logged)} docs (k={k}, pool={pool})"
    assert len(generator_docs) >= 1, "generator got no evidence"
    logged_exact = [d.metadata["title"] for d in result["generator_documents"]]
    assert logged_exact == generator_docs, "logged evidence differs from what the generator saw"


def test_ranker_priority_is_respected(monkeypatch):
    """At k=1 the kept doc must be the ranker's #1 choice (the newest repair doc),
    not simply the first doc in retrieval order (the same doc Basic RAG gets)."""
    result, logged, generator_docs = run_graph(1, 3, monkeypatch)
    newest = result["documents"][-1].metadata["title"]
    assert generator_docs == [newest], f"kept {generator_docs}, ranker's top choice was {newest}"


@pytest.mark.parametrize("mode", ["no_docs", "nothing", "garbage", "duplicates"])
@pytest.mark.parametrize("k", [1, 3, 5])
def test_fallback_paths_respect_cap(mode, k, monkeypatch):
    """Ranker returns no docs / nothing at all / out-of-range indices / duplicates."""
    RANKER_MODE["mode"] = mode
    try:
        result, logged, generator_docs = run_graph(k, 3, monkeypatch)
    finally:
        RANKER_MODE["mode"] = "adversarial"
    assert 1 <= len(generator_docs) <= k, f"{mode}: generator saw {len(generator_docs)} docs (k={k})"
    assert len(set(generator_docs)) == len(generator_docs), f"{mode}: duplicate docs {generator_docs}"
