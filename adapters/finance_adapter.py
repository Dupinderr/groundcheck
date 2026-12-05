"""Financial Insight Copilot (v1 text-to-SQL path)."""

from adapters._bridge import AppWorker
from groundcheck import AppResponse

_worker = AppWorker("finance_worker.py", "FINANCE_APP_PATH", "FINANCE_PYTHON", ".venv")


def run(question: str) -> AppResponse:
    return _worker.ask(question)
