from groundcheck.guardrail import with_guardrail
from groundcheck.judge import JudgeError
from groundcheck.models import SAFE_MESSAGE
from tests.conftest import FakeJudge, adapter_for, claims, verdicts


def guard(answer, contexts, judge, **kwargs):
    return with_guardrail(adapter_for(answer, *contexts), judge, **kwargs)("Who?")


def judge_with(*labels):
    return FakeJudge(Claims=[claims(*labels)], Verdicts=[verdicts(*labels)])


def test_supported_answer_passes(context):
    response = guard("Ariadne.", [context], judge_with("supported"))
    assert response.answer == "Ariadne."
    assert response.meta["guardrail"]["blocked"] is False
    assert response.latency_ms >= response.meta["guardrail"]["added_ms"]


def test_low_support_is_blocked_and_original_kept(context):
    response = guard("Hera.", [context], judge_with("unsupported"))
    info = response.meta["guardrail"]
    assert response.answer == SAFE_MESSAGE
    assert info["reason"] == "low_support" and info["original_answer"] == "Hera."
    assert info["unsupported_claims"] == ["unsupported"]


def test_threshold_is_inclusive(context):
    labels = ["supported"] * 4 + ["unsupported"]
    assert not guard("x", [context], judge_with(*labels), threshold=0.8).meta["guardrail"][
        "blocked"
    ]
    assert guard("x", [context], judge_with(*labels), threshold=0.81).meta["guardrail"]["blocked"]


def test_claims_without_context_are_blocked():
    response = guard("Hera.", [], FakeJudge(Claims=[claims("a")]), threshold=0.0)
    assert response.meta["guardrail"]["reason"] == "no_context"


def test_greeting_without_context_passes():
    response = guard("Hello!", [], FakeJudge(Claims=[claims()]))
    assert response.answer == "Hello!"


def test_unsupported_number_is_blocked_unless_disabled(context):
    blocked = guard("There were 42 of them.", [context], judge_with("supported"))
    assert blocked.meta["guardrail"]["reason"] == "unsupported_number"
    assert blocked.meta["guardrail"]["unsupported_numbers"] == ["42"]
    allowed = guard(
        "There were 42 of them.", [context], judge_with("supported"), check_numbers=False
    )
    assert allowed.meta["guardrail"]["blocked"] is False


def test_judge_failure_fails_closed(context):
    response = guard("x", [context], FakeJudge(Claims=[JudgeError("bad")]))
    assert response.meta["guardrail"]["reason"] == "judge_error"


def test_existing_meta_is_preserved(context):
    def run(question):
        response = adapter_for("Ariadne.", context)(question)
        response.meta = {"sql": "SELECT 1"}
        return response

    response = with_guardrail(run, judge_with("supported"))("Who?")
    assert response.meta["sql"] == "SELECT 1"
