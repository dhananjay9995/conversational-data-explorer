import os, json, re
from typing import Dict, Any

def _extract_json(text: str) -> Dict[str, Any]:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except Exception:
        return {}

def llm_detect(message: str) -> Dict[str, Any]:
    """Use local Ollama (ChatOllama). If unavailable, return {} for keyword fallback."""
    try:
        from langchain_community.chat_models import ChatOllama
        model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        base_url = os.getenv("OLLAMA_BASE_URL")  # e.g., http://127.0.0.1:11434
        llm = ChatOllama(model=model, temperature=0, base_url=base_url) if base_url else ChatOllama(model=model, temperature=0)

        prompt = (
            "You are a router for a CSV data-exploration agent. "
            "Return ONLY compact JSON with keys: intent (ask_schema|ask_aggregate|ask_plot|clarify), "
            "group_by (optional string), metric (optional string), "
            "top_k (optional int), filters (optional object).\n\n"
            f"Message: {message}\n\nReturn JSON only."
        )
        resp = llm.invoke(prompt)
        text = getattr(resp, "content", str(resp)) or ""
        data = _extract_json(text.strip())
        if data:
            data["__router"] = "ollama"
        return data
    except Exception:
        return {}
