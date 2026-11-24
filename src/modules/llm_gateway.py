"""Optional API gateway for OpenAI models.

Default (LLM_GATEWAY unset): models are called directly through the OpenAI API, as in the paper.
LLM_GATEWAY=openrouter: the same OpenAI model snapshots are called through OpenRouter's
OpenAI-compatible endpoint (served by OpenAI). Needs OPENROUTER_API_KEY.
"""
import os

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Exact snapshots used in all experiments.
_OPENROUTER_MODELS = {
    "gpt-4o": "openai/gpt-4o-2024-08-06",
    "gpt-4o-mini": "openai/gpt-4o-mini-2024-07-18",
    "gpt-4.1": "openai/gpt-4.1",            # single snapshot: gpt-4.1-2025-04-14
    "gpt-4.1-mini": "openai/gpt-4.1-mini",  # single snapshot: gpt-4.1-mini-2025-04-14
    "text-embedding-3-small": "openai/text-embedding-3-small",
}


def use_openrouter() -> bool:
    return os.getenv("LLM_GATEWAY", "").strip().lower() == "openrouter"


def _bare(name: str) -> str:
    return name.split(":", 1)[1] if name.startswith("openai:") else name


def chat_model(name: str, temperature: float, max_retries: int = 3):
    """Chat model for 'openai:<model>' or '<model>'."""
    if use_openrouter():
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=_OPENROUTER_MODELS[_bare(name)], temperature=temperature, max_retries=max_retries,
                          base_url=OPENROUTER_BASE_URL, api_key=os.environ["OPENROUTER_API_KEY"])
    from langchain.chat_models import init_chat_model
    full = name if ":" in name else f"openai:{name}"
    return init_chat_model(full, temperature=temperature, max_retries=max_retries)


def embeddings(model: str):
    from langchain_openai import OpenAIEmbeddings
    if use_openrouter():
        return OpenAIEmbeddings(model=_OPENROUTER_MODELS[model], base_url=OPENROUTER_BASE_URL,
                                api_key=os.environ["OPENROUTER_API_KEY"], check_embedding_ctx_length=False)
    return OpenAIEmbeddings(model=model)
