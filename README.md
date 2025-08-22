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

## Setup
python -m venv .venv
source .venv/bin/activate    # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

### Start Ollama (no OpenAI key)
ollama serve
ollama pull llama3.2:3b

## Run the API
python -m uvicorn src.app:app --reload --port 8006
# http://127.0.0.1:8006/docs
open the url in web to run the application
(it can be any port, you can generally start using port 8000)

## How to Use (Swagger)
1) POST /upload → select data/sample_sales.csv → copy session_id
2) POST /chat → examples:
   { "session_id": "PASTE_FROM_UPLOAD", "message": "show columns" }
   { "session_id": "PASTE_FROM_UPLOAD", "message": "top 5 categories by revenue" }
   { "session_id": "PASTE_FROM_UPLOAD", "message": "plot revenue over time" }
# Open charts at: http://127.0.0.1:8006/artifact/<filename>.png
