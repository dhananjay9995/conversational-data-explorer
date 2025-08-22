from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict
import os, uuid

from src.agent.graph import build_graph
from src.agent.memory import SessionState

app = FastAPI(title="Conversational Data Explorer (Ollama LLM)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ARTIFACTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "artifacts"))
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(ARTIFACTS_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

graph = build_graph()
sessions: Dict[str, SessionState] = {}

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str

@app.get("/", response_class=PlainTextResponse)
async def home():
    return "OK - open /docs for the API. Healthcheck at /healthz."

@app.get("/healthz", response_class=PlainTextResponse)
async def healthz():
    return "healthy"

@app.post("/upload")
async def upload(file: UploadFile = File(...), session_id: Optional[str] = Form(None)):
    sid = session_id or str(uuid.uuid4())
    dest = os.path.join(DATA_DIR, file.filename)
    with open(dest, "wb") as f:
        f.write(await file.read())
    state = sessions.get(sid) or SessionState()
    state.dataset_path = dest
    sessions[sid] = state
    return {"session_id": sid, "filename": file.filename, "dataset_path": dest}

@app.post("/chat")
async def chat(req: ChatRequest):
    sid = req.session_id or str(uuid.uuid4())
    state = sessions.get(sid) or SessionState()
    try:
        out = graph.invoke({"message": req.message, "state": state})
        sessions[sid] = out.get("state", state)

        dump = sessions[sid].model_dump() if hasattr(sessions[sid], "model_dump") else sessions[sid].dict()

        return JSONResponse(content={
            "session_id": sid,
            "reply": out.get("reply"),
            "artifacts": out.get("artifacts", []),
            "state": dump,
            "router": out.get("debug_router")
        })
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/artifact/{name}")
async def get_artifact(name: str):
    path = os.path.join(ARTIFACTS_DIR, name)
    if not os.path.exists(path):
        return JSONResponse(status_code=404, content={"error": "Not found"})
    return FileResponse(path)
