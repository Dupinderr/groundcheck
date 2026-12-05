from groundcheck.judge import JudgeError
from groundcheck.metrics.faithfulness import evaluate_faithfulness
from groundcheck.models import SAFE_MESSAGE
from tests.conftest import FakeJudge, claims, verdicts


def test_score_is_supported_over_total(context):
    judge = FakeJudge(Claims=[claims("a", "b")], Verdicts=[verdicts("supported", "unsupported")])
    result = evaluate_faithfulness("q", "answer", [context], judge)
    assert result.status == "scored" and result.score == 0.5


def test_context_source_reaches_the_judge(context):
    judge = FakeJudge(Claims=[claims("a")], Verdicts=[verdicts("supported")])
    evaluate_faithfulness("q", "answer", [context], judge)
    assert "source: odyssey.txt" in judge.prompts[-1]


def test_no_claims_is_not_applicable(context):
    judge = FakeJudge(Claims=[claims()])
    assert evaluate_faithfulness("q", "I don't know.", [context], judge).status == "n/a"


def test_empty_and_blocked_answers_skip_the_judge(context):
    for answer in ("", SAFE_MESSAGE):
        assert evaluate_faithfulness("q", answer, [context], FakeJudge()).status == "n/a"


def test_no_context_means_everything_unsupported():
    result = evaluate_faithfulness("q", "answer", [], FakeJudge(Claims=[claims("a", "b")]))
    assert result.score == 0.0 and len(result.claims) == 2


def test_judge_failure_is_recorded_not_raised(context):
    judge = FakeJudge(Claims=[JudgeError("bad json")])
    result = evaluate_faithfulness("q", "answer", [context], judge)
    assert result.status == "judge_error" and result.score is None
