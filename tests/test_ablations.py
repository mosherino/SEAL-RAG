"""Ablation switches: each one changes exactly one thing; all OFF = the capped SEAL-RAG method."""
import asyncio
import re

import pytest
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from src.modules.configuration import Configuration
from src.workflow_manager import build_seal_rag_graph
from tests import test_evidence_cap as base

PROMPTS = []
GATE = {"answer": "no"}


def _structured(schema):
    inner = base._structured(schema)
    if schema.__name__ == "RepairDecisionOutput":
        return RunnableLambda(lambda p: schema(can_answer_original_query=GATE["answer"], reasoning="CHAIN-REASONING"))
    return inner


class FakeLLM(RunnableLambda):
    def __init__(self):
        def generate(prompt_value):
            text = prompt_value.to_string()
            PROMPTS.append(text)
            return AIMessage(content="answer")
        super().__init__(generate)

    def with_structured_output(self, schema):
        return _structured(schema)


def run(k, L, monkeypatch, **switches):
    retriever = base.FakeRetriever(k)
    monkeypatch.setattr(Configuration, "build_llm", lambda self: FakeLLM())
    monkeypatch.setattr(Configuration, "build_extraction_llm", lambda self: FakeLLM())
    monkeypatch.setattr(Configuration, "build_retriever", lambda self: retriever)
    PROMPTS.clear()
    result = asyncio.run(build_seal_rag_graph().ainvoke(
        {"user_query": "Who is linked to whom?"},
        config={"configurable": {"retriever_k": k, "repair_loop_limit": L, **switches}},
    ))
    gen_prompt = PROMPTS[-1] if PROMPTS else ""  # empty when another LLM generated the answer
    return result, gen_prompt, re.findall(r"\[Doc \d+\]: (Doc-\d+)", gen_prompt)


@pytest.mark.parametrize("k", [1, 3])
def test_defaults_keep_cap_and_ledger(k, monkeypatch):
    result, prompt, docs = run(k, 3, monkeypatch)
    assert 1 <= len(docs) <= k
    assert "CHAIN-REASONING" in prompt and "linked_to" in prompt


@pytest.mark.parametrize("k", [1, 3])
def test_no_ledger_removes_entities_and_reasoning_only(k, monkeypatch):
    result, prompt, docs = run(k, 3, monkeypatch, ablation_no_ledger=True)
    assert "CHAIN-REASONING" not in prompt
    assert "linked_to" not in prompt.split("**DOCUMENTS:**")[0]
    assert 1 <= len(docs) <= k  # evidence cap unchanged


@pytest.mark.parametrize("k", [1, 3])
def test_append_pool_gives_whole_pool(k, monkeypatch):
    result, prompt, docs = run(k, 3, monkeypatch, ablation_append_pool=True)
    pool = [d.metadata["title"] for d in result["documents"]]
    assert docs == pool and len(pool) == k * 4
    assert "CHAIN-REASONING" in prompt  # ledger unchanged


def test_no_gate_runs_full_budget(monkeypatch):
    GATE["answer"] = "yes"
    try:
        r_gate, _, _ = run(1, 3, monkeypatch)
        r_nogate, _, _ = run(1, 3, monkeypatch, ablation_no_gate=True)
    finally:
        GATE["answer"] = "no"
    assert (r_gate.get("repair_loop_count") or 0) == 0  # gate says "yes" -> stop at once
    assert r_nogate["repair_loop_count"] == 3          # gate ignored -> full L


def test_generator_model_switch_only_changes_the_generator(monkeypatch):
    """generator_model routes ONLY the final answer to another LLM; controller calls stay on build_llm."""
    gen_calls = []

    class GenLLM(RunnableLambda):
        def __init__(self):
            super().__init__(lambda p: (gen_calls.append(p.to_string()), AIMessage(content="gen"))[1])

    monkeypatch.setattr(Configuration, "build_generator_llm",
                        lambda self: GenLLM() if self.generator_model else self.build_llm())
    result, prompt, docs = run(1, 3, monkeypatch)                      # default: same model
    assert gen_calls == [] and result["final_answer"] == "answer"
    result, prompt, docs = run(1, 3, monkeypatch, generator_model="ollama:x")
    assert len(gen_calls) == 1 and result["final_answer"] == "gen"
    assert "**DOCUMENTS:**" in gen_calls[0]                            # it received the generator prompt
    assert not any("**DOCUMENTS:**" in p for p in PROMPTS)             # controller LLM never generated the answer
    assert 1 <= len(re.findall(r"\[Doc \d+\]: (Doc-\d+)", gen_calls[0])) <= 1  # cap unchanged
