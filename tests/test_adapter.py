import sys

import pytest

from adapters._bridge import AppWorker
from groundcheck.adapter import load_adapter


def test_load_adapter_from_string():
    run = load_adapter("adapters.fake_adapter:run")
    assert run("Who killed Medusa?").answer == "Perseus killed Medusa."


@pytest.mark.parametrize("spec", ["adapters.fake_adapter", "adapters.fake_adapter:missing"])
def test_bad_adapter_string(spec):
    with pytest.raises(ValueError):
        load_adapter(spec)


def test_worker_bridge_round_trip(tmp_path, monkeypatch):
    """A real subprocess, with a stand-in for the finance app's data_agent module."""
    (tmp_path / "data_agent.py").write_text(
        "MODEL = 'stub'\n"
        "def query_financial_data(question, explain):\n"
        "    print('app noise on stdout')\n"
        "    if question == 'boom':\n"
        "        raise KeyError('boom')\n"
        "    return {'ok': True, 'sql': \"SELECT 14 AS c WHERE y = '2025'\",\n"
        "            'rows': [{'c': 5.5}], 'row_count': 1, 'answer': 'It was 5.5.'}\n"
    )
    monkeypatch.setenv("STUB_APP_PATH", str(tmp_path))
    monkeypatch.setenv("STUB_PYTHON", sys.executable)
    worker = AppWorker("finance_worker.py", "STUB_APP_PATH", "STUB_PYTHON", ".venv")
    try:
        response = worker.ask("what?")
        assert response.answer == "It was 5.5."
        assert response.contexts[0].numeric_text == "5.5"
        assert "SELECT 14" in response.contexts[0].text
        with pytest.raises(RuntimeError, match="KeyError"):
            worker.ask("boom")
        assert worker.ask("again").answer == "It was 5.5."
    finally:
        worker.process.kill()


def test_worker_requires_app_path(monkeypatch):
    monkeypatch.delenv("NOPE_PATH", raising=False)
    with pytest.raises(RuntimeError, match="NOPE_PATH"):
        AppWorker("finance_worker.py", "NOPE_PATH", "NOPE_PYTHON", ".venv").ask("q")
