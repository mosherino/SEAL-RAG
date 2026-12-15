"""LLM gateway switch: default = OpenAI direct (as in the paper); LLM_GATEWAY=openrouter = same snapshots via OpenRouter."""
from src.modules.configuration import Configuration
from src.modules import llm_gateway


def test_default_is_openai_direct(monkeypatch):
    monkeypatch.delenv("LLM_GATEWAY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    llm = Configuration(model="openai:gpt-4o").build_llm()
    assert llm.model_name == "gpt-4o"
    assert not (llm.openai_api_base or "").startswith(llm_gateway.OPENROUTER_BASE_URL)
    ext = Configuration(model="openai:gpt-4o-mini").build_extraction_llm()
    assert ext.temperature == 0.2  # extraction temperature unchanged


def test_openrouter_uses_same_dated_snapshots(monkeypatch):
    monkeypatch.setenv("LLM_GATEWAY", "openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    cfg = Configuration(model="openai:gpt-4o-mini")
    llm, ext = cfg.build_llm(), cfg.build_extraction_llm()
    assert llm.model_name == "openai/gpt-4o-mini-2024-07-18" and llm.openai_api_base == llm_gateway.OPENROUTER_BASE_URL
    assert llm.temperature == 0.0 and ext.temperature == 0.2
    assert Configuration(model="openai:gpt-4o").build_llm().model_name == "openai/gpt-4o-2024-08-06"
    emb = llm_gateway.embeddings("text-embedding-3-small")
    assert emb.model == "openai/text-embedding-3-small"


def test_openrouter_rate_limit_only_on_limited_models(monkeypatch):
    monkeypatch.setenv("LLM_GATEWAY", "openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    a, b = llm_gateway.chat_model("gpt-4o", 0), llm_gateway.chat_model("openai:gpt-4o", 0)
    assert a.rate_limiter is not None and a.rate_limiter is b.rate_limiter   # one shared limiter
    assert llm_gateway.chat_model("gpt-4o-mini", 0).rate_limiter is None     # mini: full speed
    monkeypatch.delenv("LLM_GATEWAY")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    assert llm_gateway.chat_model("gpt-4o", 0).rate_limiter is None          # default OpenAI: unchanged
