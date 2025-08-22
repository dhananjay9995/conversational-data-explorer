from typing import Dict, Any
from langgraph.graph import StateGraph, END
from .intent import detect_intent_and_params
from .memory import SessionState
from . import tools

def build_graph():
    def router(inputs: dict) -> dict:
        msg = inputs.get("message", "")
        state: SessionState = inputs.get("state")
        routed = detect_intent_and_params(msg)  # intent + params + __router
        return {"state": state, "message": msg, **routed}

    def memory_node(inputs: dict) -> dict:
        state: SessionState = inputs["state"]
        state.remember("user", inputs["message"])
        inputs["state"] = state
        return inputs

    def tool_selector(inputs: dict) -> dict:
        inputs["selected"] = inputs.get("intent")
        return inputs

    def tool_node(inputs: dict) -> dict:
        state: SessionState = inputs["state"]
        intent = inputs.get("intent", "clarify")
        reply = ""
        artifacts = []

        if not state.dataset_path and intent != "clarify":
            return {"reply": "Please upload a CSV first via /upload, then ask your question.",
                    "artifacts": [], "state": state, "__router": inputs.get("__router")}

        if intent == "ask_schema":
            info = tools.describe_schema(state.dataset_path)
            reply = f"Columns: {info['columns']}\nDtypes: {info['dtypes']}\nSample: {info['head']}"
        elif intent == "ask_aggregate":
            group_by = inputs.get("group_by", "category")
            metric   = inputs.get("metric", "revenue")
            top_k    = int(inputs.get("top_k", 5) or 5)
            out = tools.aggregate_query(state.dataset_path, group_by=group_by, metric=metric, top_k=top_k, filters=state.filters)
            if "error" in out:
                reply = out["error"]
            else:
                artifacts.append(out["artifact"])
                reply = (f"Top {top_k} {group_by} by {metric}. Chart: /artifact/{out['artifact']}")
        elif intent == "ask_plot":
            x = "date"
            y = inputs.get("metric", "revenue")
            out = tools.plot_query(state.dataset_path, x=x, y=y, filters=state.filters)
            if "error" in out:
                reply = out["error"]
            else:
                artifacts.append(out["artifact"])
                reply = f"{y} over {x}. Chart: /artifact/{out['artifact']}"
        elif intent == "clarify":
            reply = ("What would you like to do? For example: 'show columns', 'top 5 categories by revenue', 'plot revenue over time'.")
        else:
            reply = "I can analyze your CSV. Try: 'show columns' or 'top 5 categories by revenue'."

        state.remember("assistant", reply)
        return {"reply": reply, "artifacts": artifacts, "state": state, "__router": inputs.get("__router")}

    def responder(inputs: dict) -> dict:
        return {"reply": inputs.get("reply"),
                "artifacts": inputs.get("artifacts", []),
                "state": inputs["state"],
                "debug_router": inputs.get("__router")}

    g = StateGraph(dict)
    g.add_node("router", router)
    g.add_node("memory", memory_node)
    g.add_node("tool_selector", tool_selector)
    g.add_node("tool_node", tool_node)
    g.add_node("responder", responder)

    g.set_entry_point("router")
    g.add_edge("router", "memory")
    g.add_edge("memory", "tool_selector")
    g.add_edge("tool_selector", "tool_node")
    g.add_edge("tool_node", "responder")
    g.add_edge("responder", END)
    return g.compile()
