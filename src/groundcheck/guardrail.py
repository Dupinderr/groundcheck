"""Grounding guardrail: replace answers the retrieved context does not support."""

import time

from groundcheck.adapter import Adapter
from groundcheck.metrics.faithfulness import evaluate_faithfulness
from groundcheck.metrics.numeric import check_numbers as find_numbers
from groundcheck.models import SAFE_MESSAGE, AppResponse

DEFAULT_THRESHOLD = 0.8


def apply_guardrail(
    question: str,
    response: AppResponse,
    judge,
    threshold: float = DEFAULT_THRESHOLD,
    check_numbers: bool = True,
) -> AppResponse:
    started = time.perf_counter()
    faith = evaluate_faithfulness(question, response.answer, response.contexts, judge)
    bad_numbers = []
    if check_numbers and response.answer.strip() != SAFE_MESSAGE:
        checks = find_numbers(question, response.answer, response.contexts)
        bad_numbers = [c.raw for c in checks if not c.consistent]

    reason = None
    if faith.status == "judge_error":
        reason = "judge_error"  # fail closed: unverified is treated as unsupported
    elif faith.status == "scored" and not response.contexts:
        reason = "no_context"
    elif faith.status == "scored" and faith.score < threshold:
        reason = "low_support"
    elif bad_numbers:
        reason = "unsupported_number"

    info = {
        "blocked": reason is not None,
        "reason": reason,
        "support_ratio": faith.score,
        "unsupported_claims": [c.claim for c in faith.claims if c.label == "unsupported"],
        "unsupported_numbers": bad_numbers,
    }
    answer = response.answer
    if reason:
        info["original_answer"] = response.answer
        answer = SAFE_MESSAGE
    # Verification is part of what the user waits for, so it counts towards latency.
    info["added_ms"] = (time.perf_counter() - started) * 1000
    latency = response.latency_ms
    if latency is not None:
        latency += info["added_ms"]
    update = {"answer": answer, "latency_ms": latency, "meta": {**response.meta, "guardrail": info}}
    return response.model_copy(update=update)


def with_guardrail(
    adapter_fn: Adapter, judge, threshold: float = DEFAULT_THRESHOLD, check_numbers: bool = True
) -> Adapter:
    def guarded(question: str) -> AppResponse:
        started = time.perf_counter()
        response = adapter_fn(question)
        if response.latency_ms is None:
            response.latency_ms = (time.perf_counter() - started) * 1000
        return apply_guardrail(question, response, judge, threshold, check_numbers)

    return guarded
