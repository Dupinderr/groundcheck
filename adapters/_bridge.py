"""Run an app inside its own virtualenv and talk to it over stdin/stdout.

The apps pin different, conflicting dependencies, so they cannot share one
environment with each other or with GroundCheck. A long-lived worker process
loads the app once and answers one JSON line per question.
"""

import atexit
import json
import os
import subprocess
from pathlib import Path

from groundcheck import AppResponse

MARKER = "@@GROUNDCHECK@@"


class AppWorker:
    def __init__(self, script: str, path_var: str, python_var: str, default_venv: str):
        self.script = Path(__file__).parent / "workers" / script
        self.path_var = path_var
        self.python_var = python_var
        self.default_venv = default_venv
        self.process = None

    def ask(self, question: str) -> AppResponse:
        if self.process is None or self.process.poll() is not None:
            self._start()
        self.process.stdin.write(json.dumps({"question": question}) + "\n")
        self.process.stdin.flush()
        for line in self.process.stdout:
            if line.startswith(MARKER):
                payload = json.loads(line[len(MARKER) :])
                if "error" in payload:
                    raise RuntimeError(payload["error"])
                return AppResponse.model_validate(payload)
        code = self.process.wait()
        raise RuntimeError(f"app worker exited with code {code}; see its error output above")

    def _start(self) -> None:
        app_path = os.getenv(self.path_var)
        if not app_path or not Path(app_path).is_dir():
            raise RuntimeError(f"set {self.path_var} in .env to the app's folder")
        python = os.getenv(self.python_var) or str(
            Path(app_path) / self.default_venv / "bin/python"
        )
        if not Path(python).exists():
            raise RuntimeError(f"no Python at {python}; set {self.python_var} in .env")
        self.process = subprocess.Popen(
            [python, "-u", str(self.script.resolve()), app_path],
            cwd=app_path,
            # An empty variable would stop the app from loading its own value from its .env.
            env={key: value for key, value in os.environ.items() if value},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        atexit.register(self.process.terminate)
