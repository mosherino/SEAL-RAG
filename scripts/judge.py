"""Correctness judge, taken VERBATIM from experiment.ipynb (not retyped).

The EvaluationResult class and correctness_prompt are sliced out of the notebook
cell and executed, so the judge is identical to the one used for the released runs.
Judge model: gpt-4o, temperature 0, structured output (reasoning, score).
"""
import hashlib
import json
import re
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.modules.llm_gateway import chat_model  # noqa: E402
from pydantic import BaseModel, Field

REPO = Path(__file__).resolve().parents[1]
JUDGE_MODEL = "gpt-4o"


def _load_from_notebook():
    nb = json.loads((REPO / "experiment.ipynb").read_text())
    src = next("".join(c["source"]) for c in nb["cells"]
               if c["cell_type"] == "code" and "correctness_prompt = ChatPromptTemplate" in "".join(c["source"]))
    start = src.index("class EvaluationResult")
    m = re.search(r"correctness_prompt = ChatPromptTemplate\.from_messages\(\[.*?\n\]\)\n", src[start:], flags=re.S)
    snippet = src[start: start + m.end()]
    ns = {"BaseModel": BaseModel, "Field": Field, "ChatPromptTemplate": ChatPromptTemplate}
    exec(snippet, ns)  # noqa: S102 - executes the repo's own notebook code
    return ns["EvaluationResult"], ns["correctness_prompt"], hashlib.sha256(snippet.encode()).hexdigest()[:12]


EvaluationResult, correctness_prompt, JUDGE_PROMPT_SHA = _load_from_notebook()


def build_judge(callbacks=None):
    llm = chat_model(JUDGE_MODEL, temperature=0)
    return correctness_prompt | llm.with_structured_output(EvaluationResult, include_raw=True)


async def judge(chain, question, answer, ground_truth, config=None):
    out = await chain.ainvoke({"question": question, "agent_answer": answer, "ground_truth": ground_truth},
                              config=config or {})
    parsed = out.get("parsed")
    if parsed is None:
        return {"judge_score": None, "judge_reasoning": None, "judge_error": str(out.get("parsing_error"))}
    return {"judge_score": bool(parsed.score), "judge_reasoning": parsed.reasoning, "judge_error": None}
