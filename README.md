# Conversational Data Explorer (LangGraph + Ollama)

LLM-based conversational agent that explores CSV files with **multi-turn memory**, **tool use** (Pandas + Matplotlib), and a modular **LangGraph** flow.  
Runs fully locally with **Ollama** (no OpenAI key required).

---

## ✨ Features (Must-haves covered)
- **LangGraph orchestration** with clear nodes:
  `Router → Memory → Tool Selection → Tool → Responder → END`
- **Multi-turn memory** per `session_id` using `SessionState`
- **Tool invocation**:
  - `describe_schema` → columns, dtypes, sample rows
  - `aggregate_query` → top-k group aggregation + **bar chart**
  - `plot_query` → time-series **line chart**
- **Fallback behavior**: if the LLM returns vague intent, a simple keyword router keeps the system usable
- **Artifacts endpoint**: all generated charts are served via `/artifact/{name}.png`

---
