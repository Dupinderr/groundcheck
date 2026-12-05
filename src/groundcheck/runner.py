"""Run a dataset through an adapter (optionally guarded) and score every item."""

import json
import subprocess
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from groundcheck.guardrail import apply_guardrail
from groundcheck.judge import JudgeError, JudgeUnavailable, judge_correctness
from groundcheck.metrics.faithfulness import evaluate_faithfulness
from groundcheck.metrics.hallucination import evaluate_refusal
from groundcheck.metrics.numeric import evaluate_numeric
from groundcheck.metrics.retrieval import evaluate_retrieval
from groundcheck.models import AppResponse, BlockCheck, GoldenItem, ItemResult, redact


def load_results(run_dir: Path) -> list[ItemResult]:
    path = Path(run_dir) / "results.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"no results.jsonl in {run_dir}")
    return [
        ItemResult.model_validate_json(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def replay_adapter(run_dir: Path) -> Callable[[GoldenItem], AppResponse]:
    """Reuse the app answers of an earlier run, so before/after is a paired comparison."""
    previous = {r.id: r for r in load_results(run_dir)}

    def answer(item: GoldenItem) -> AppResponse:
        old = previous.get(item.id)
        if old is None:
            raise LookupError(f"item {item.id} is not in the replayed run")
        if old.app_error:
            raise RuntimeError(f"replayed run failed here: {old.app_error}")
        if old.blocked:
            raise RuntimeError("cannot replay a guarded run; replay the baseline")
        if old.question != item.question:
            raise RuntimeError("question changed since the replayed run")
        return AppResponse(
            answer=old.answer, contexts=old.contexts, latency_ms=old.latency_ms, meta=old.meta
        )

    return answer


def evaluate_item(
    item: GoldenItem,
    get_response: Callable[[GoldenItem], AppResponse],
    judge=None,
    guardrail: dict | None = None,
) -> ItemResult:
    result = ItemResult(
        id=item.id,
        app=item.app,
        question=item.question,
        answerable=item.answerable,
        tags=item.tags,
        reference_answer=item.reference_answer,
    )
    try:
        started = time.perf_counter()
        response = get_response(item)
        if response.latency_ms is None:
            response.latency_ms = (time.perf_counter() - started) * 1000
    except Exception as e:  # the app under test may fail in any way
        result.app_error = redact(f"{type(e).__name__}: {e}")
        return result

    tokens_before = judge.tokens_used if judge else 0
    if guardrail is not None:
        response = apply_guardrail(item.question, response, judge, **guardrail)

    result.answer = response.answer
    result.contexts = response.contexts
    result.latency_ms = response.latency_ms
    result.meta = response.meta
    result.retrieval = evaluate_retrieval(item, response.contexts)
    result.numeric = evaluate_numeric(
        item.question, response.answer, response.contexts, item.numeric_facts
    )
    if judge:
        if item.answerable:
            result.faithfulness = evaluate_faithfulness(
                item.question, response.answer, response.contexts, judge
            )
        else:
            result.hallucination = evaluate_refusal(item.question, response.answer, judge)
        if result.blocked and item.answerable:
            result.block_check = _check_block(item, response, judge)
        result.judge_tokens = judge.tokens_used - tokens_before
    return result


def _check_block(item: GoldenItem, response: AppResponse, judge) -> BlockCheck:
    original = response.meta["guardrail"]["original_answer"]
    try:
        verdict = judge_correctness(judge, item.question, item.reference_answer, original)
    except JudgeError as e:
        return BlockCheck(status="judge_error", reason=str(e))
    return BlockCheck(status="scored", original_correct=verdict.correct, reason=verdict.reason)


def run_dataset(
    items: list[GoldenItem],
    get_response: Callable[[GoldenItem], AppResponse],
    out_dir: Path,
    config: dict,
    judge=None,
    guardrail: dict | None = None,
    resume: bool = False,
    on_result: Callable[[ItemResult], None] | None = None,
    app_delay: float = 0.0,
) -> list[ItemResult]:
    """Results are written after every item, so an interrupted run can be resumed."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.jsonl"
    done = {}
    if resume and results_path.exists():
        _check_resumable(out_dir, config)
        done = {r.id: r for r in load_results(out_dir) if not r.app_error}

    config = {**config, "complete": False, **_environment()}
    _write_config(out_dir, config)
    results = [done[i.id] for i in items if i.id in done]
    results_path.write_text("".join(r.model_dump_json() + "\n" for r in results), encoding="utf-8")
    try:
        for number, item in enumerate(i for i in items if i.id not in done):
            if number and app_delay:
                time.sleep(app_delay)
            result = evaluate_item(item, get_response, judge, guardrail)
            results.append(result)
            with results_path.open("a", encoding="utf-8") as f:
                f.write(result.model_dump_json() + "\n")
            if on_result:
                on_result(result)
    except JudgeUnavailable:
        _write_config(out_dir, config)
        raise
    _write_config(out_dir, {**config, "complete": True})
    return results


def _check_resumable(out_dir: Path, config: dict) -> None:
    path = out_dir / "config.json"
    if not path.exists():
        return
    old = json.loads(path.read_text(encoding="utf-8"))
    for key in ("dataset_hash", "adapter", "judge_model", "guardrail"):
        if old.get(key) != config.get(key):
            raise ValueError(f"cannot resume: '{key}' differs from the earlier run")


def _write_config(out_dir: Path, config: dict) -> None:
    (out_dir / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def _environment() -> dict:
    def git(*args):
        try:
            done = subprocess.run(["git", *args], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return done.stdout.strip() if done.returncode == 0 else None

    status = git("status", "--porcelain", "--", "src", "adapters", "datasets")
    return {
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty": None if status is None else bool(status),
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
    }
