"""Greek Mythology RAG (LangGraph + Chroma)."""

from adapters._bridge import AppWorker
from groundcheck import AppResponse

_worker = AppWorker("mythology_worker.py", "MYTHOLOGY_APP_PATH", "MYTHOLOGY_PYTHON", "venv")


def run(question: str) -> AppResponse:
    return _worker.ask(question)
