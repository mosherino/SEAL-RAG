"""Define the configurable parameters for the agent."""

from typing import Annotated, Literal, Optional
from pydantic import BaseModel, Field

from langchain.chat_models import init_chat_model
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore

from src.modules.llm_gateway import chat_model, embeddings as gateway_embeddings

class Configuration(BaseModel):
    """Configuration for the agent and resource builders."""

    model: Annotated[
            Literal[
                "openai:gpt-4o-mini",
                "openai:gpt-4o",
                "openai:gpt-3.5-turbo",
                "openai:gpt-4.1",
                "openai:gpt-4.1-mini"
            ],
            {"__template_metadata__": {"kind": "llm"}},
        ] = Field(
            default="openai:gpt-4o",
            description="Provider:model, e.g. 'openai:gpt-4o'."
    )

    # LLM tunables
    temperature: Annotated[
        float,
        {"__template_metadata__": {"kind": "number", "min": 0.0, "max": 1.0}},
    ] = Field(
        default=0.0,
        description="Sampling temperature for the chat model.",
    )

    # Dedicated temperature for extraction (slightly warmer for recall)
    extraction_temperature: Annotated[
        float,
        {"__template_metadata__": {"kind": "number", "min": 0.0, "max": 1.0}},
    ] = Field(
        default=0.2,
        description="Sampling temperature used only for entity/relationship extraction.",
    )

    max_retries: Annotated[
        int,
        {"__template_metadata__": {"kind": "number", "min": 0, "max": 10}},
    ] = Field(
        default=3,
        description="Maximum retry attempts for LLM calls.",
    )

    retriever_k: Annotated[
        int,
        {"__template_metadata__": {"kind": "number", "min": 1, "max": 7}}
    ] = Field(
        default=5,
        description="Documents retrieved per query, and the evidence budget: at most k documents are passed to the generator. Value between 1 and 7."
    )

    # Embedding model (OpenAI)
    embed_model: Annotated[
        Literal[
            "text-embedding-3-small",
            "text-embedding-3-large",
            "text-embedding-ada-002",
        ],
        {"__template_metadata__": {"kind": "select"}},
    ] = Field(
        default="text-embedding-3-small",
        description="OpenAI embedding model to use for vectorization.",
    )

    # Retriever selection and Pinecone settings
    retriever: Annotated[
        Literal[
            "pinecone"
        ],
        {"__template_metadata__": {"kind": "select"}},
    ] = Field(
        default="pinecone",
        description="The retrieval backend to use. Currently only 'pinecone' is supported.",
    )

    pinecone_index_name: Annotated[
        Literal[
            "seal-v3-hard",
            "seal-2wiki-v1" 
        ],
        {"__template_metadata__": {"kind": "select"}},
    ] = Field(
        default="seal-2wiki-v1",
        description="Pinecone index name to use for retrieval.",
    )

    pinecone_namespace: Annotated[
        Optional[str],
        {"__template_metadata__": {"kind": "text"}},
    ] = Field(
        default=None,
        description="Optional Pinecone namespace. Use None or empty to query the default namespace.",
    )

    # Repair loop behavior
    repair_loop_limit: Annotated[
        int,
        {"__template_metadata__": {"kind": "number", "min": 0, "max": 50}},
    ] = Field(
        default=5,
        description="Loop budget L: maximum number of repair (micro-query) iterations before answering. The paper uses L=5 unless stated otherwise.",
    )

    # ---- Ablation switches (revision experiments only; all OFF = the SEAL-RAG method) ----
    ablation_no_ledger: bool = Field(
        default=False,
        description="Ablation: generator gets only the evidence passages (no curated entities, no repair reasoning).",
    )
    ablation_append_pool: bool = Field(
        default=False,
        description="Ablation: generator gets the whole accumulated candidate pool instead of the ranked top-k (append instead of replace).",
    )
    ablation_no_gate: bool = Field(
        default=False,
        description="Ablation: ignore the sufficiency gate; always run the full loop budget L.",
    )

    generator_model: Optional[str] = Field(
        default=None,
        description="Ablation: model for the final answer generator only (e.g. 'ollama:gemma3:4b'). None = same as `model`.",
    )

    # ---- Builders ----

    def build_llm(self):
        """Build chat model via init_chat_model."""
        return chat_model(self.model, temperature=self.temperature, max_retries=self.max_retries)

    def build_generator_llm(self):
        """LLM for the final answer generator. Defaults to the main model (build_llm)."""
        if not self.generator_model:
            return self.build_llm()
        if self.generator_model.startswith("ollama:"):
            from langchain_ollama import ChatOllama
            return ChatOllama(model=self.generator_model.split(":", 1)[1], temperature=self.temperature,
                              num_ctx=16384, seed=20250101)
        return chat_model(self.generator_model, temperature=self.temperature, max_retries=self.max_retries)

    def build_extraction_llm(self):
        """Build chat model for extraction with a slightly higher temperature."""
        return chat_model(self.model, temperature=self.extraction_temperature, max_retries=self.max_retries)

    def build_retriever(self):
        """Build Pinecone retriever using OpenAI embeddings."""
        if self.retriever != "pinecone":
            raise ValueError(f"Unsupported retriever backend: {self.retriever}")
        embeddings = gateway_embeddings(self.embed_model)
        vectorstore = PineconeVectorStore(
            index_name=self.pinecone_index_name,
            embedding=embeddings,
            namespace=self.pinecone_namespace,
        )
        return vectorstore.as_retriever(search_kwargs={"k": self.retriever_k})