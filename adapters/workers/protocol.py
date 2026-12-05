"""Worker side of adapters/_bridge.py. Runs under the app's Python: standard library only."""

import json
import sys
import time
import traceback

MARKER = "@@GROUNDCHECK@@"


def serve(answer):
    """Call `answer(question) -> dict` for every request line until stdin closes."""
    out = sys.stdout
    sys.stdout = sys.stderr  # anything the app prints must not corrupt the protocol
    for line in sys.stdin:
        try:
            question = json.loads(line)["question"]
            started = time.perf_counter()
            payload = answer(question)
            payload["latency_ms"] = (time.perf_counter() - started) * 1000
        except Exception as e:
            traceback.print_exc()
            payload = {"error": f"{type(e).__name__}: {e}"}
        out.write(MARKER + json.dumps(payload, default=str) + "\n")
        out.flush()
