from typing import Dict, Any
from .llm_router import llm_detect

KEYWORDS = {
    "ask_schema": ["columns", "schema", "dtypes", "sample", "head"],
    "ask_aggregate": ["top", "sum", "average", "mean", "group", "total"],
    "ask_plot": ["plot", "chart", "graph", "trend", "bar", "line"],
}

def _rule_based(message: str) -> Dict[str, Any]:
    m = message.lower()
    for intent, words in KEYWORDS.items():
        if any(w in m for w in words):
            return {"intent": intent}
    if "?" not in m and len(m.split()) < 3:
        return {"intent": "clarify"}
    return {"intent": "chitchat"}

def detect_intent_and_params(message: str) -> Dict[str, Any]:
    out = llm_detect(message)
    if out and out.get("intent"):
        out["__router"] = out.get("__router", "ollama")
        return out
    rb = _rule_based(message)
    rb["__router"] = "keyword"
    return rb
