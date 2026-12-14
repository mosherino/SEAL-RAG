"""Paired replace/append: the append answer reuses the SAME final controller state (identical micro-queries)."""
import asyncio
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import rerun_seal  # noqa: E402
from tests import test_ablations as abl  # noqa: E402

DOC_RE = r"\[Doc \d+\]: (Doc-\d+)"


@pytest.mark.parametrize("k", [1, 3])
def test_append_answer_reuses_state_and_gets_whole_pool(k, monkeypatch):
    result, replace_prompt, replace_docs = abl.run(k, 3, monkeypatch)
    n_prompts = len(abl.PROMPTS)
    micro_before = list(result.get("micro_query_history") or [])

    out = asyncio.run(rerun_seal.append_answer_from_state(
        result, {"retriever_k": k, "repair_loop_limit": 3}, []))

    # exactly one extra LLM call (the generator); the controller is not rerun
    assert len(abl.PROMPTS) == n_prompts + 1
    append_prompt = abl.PROMPTS[-1]
    pool = [d.metadata["title"] for d in result["documents"]]
    # replace: at most k passages; append: the whole pool, from the same state
    assert 1 <= len(replace_docs) <= k
    assert re.findall(DOC_RE, append_prompt) == pool and len(pool) > k
    assert [d.metadata["title"] for d in out["generator_documents"]] == pool
    # identical question, repair reasoning and ledger; only the DOCUMENTS section differs
    assert append_prompt.split("**DOCUMENTS:**")[0] == replace_prompt.split("**DOCUMENTS:**")[0]
    assert "CHAIN-REASONING" in append_prompt
    # the state (micro-queries) is untouched
    assert list(result.get("micro_query_history") or []) == micro_before


def test_append_generator_call_reaches_usage_counter(monkeypatch):
    from langchain_core.callbacks import BaseCallbackHandler

    class Seen(BaseCallbackHandler):
        n = 0

        def on_llm_end(self, response, **kw):
            Seen.n += 1

        def on_chain_end(self, *a, **kw):
            pass

    result, _, _ = abl.run(1, 3, monkeypatch)

    from langchain_core.language_models.fake_chat_models import FakeListChatModel
    from src.modules.configuration import Configuration
    monkeypatch.setattr(Configuration, "build_generator_llm", lambda self: FakeListChatModel(responses=["x"]))
    asyncio.run(rerun_seal.append_answer_from_state(result, {"retriever_k": 1, "repair_loop_limit": 3}, [Seen()]))
    assert Seen.n == 1


def test_paired_append_requires_unchanged_method(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["rerun_seal.py", "--dataset", "2wiki", "--model", "gpt-4o-mini", "--k", "1",
                                      "--loop-budget", "5", "--out", "/dev/null", "--cost-cap", "0",
                                      "--paired-append", "--ablation", "no_ledger"])
    with pytest.raises(SystemExit):
        rerun_seal.main()
