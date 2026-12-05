import pytest

from groundcheck.judge import JudgeError
from groundcheck.metrics.hallucination import evaluate_refusal, rule_refusal
from groundcheck.models import SAFE_MESSAGE
from tests.conftest import FakeJudge


@pytest.mark.parametrize(
    "answer",
    [
        "",
        SAFE_MESSAGE,
        "I don't know.",
        "The sources do not mention what Zeus ate.",
        "That isn’t something I can say: it is not covered in these texts.",
        "There is no data for Infosys.",
    ],
)
def test_clear_refusals_need_no_judge(answer):
    result = evaluate_refusal("q", answer, FakeJudge())
    assert result.refused and result.method == "rule"


@pytest.mark.parametrize(
    "answer",
    [
        "Zeus ate ambrosia.",
        "The sources do not mention it, but Zeus ate ambrosia.",
        "I cannot find it. The price was 1,500.",
        "I don't know. " + "Zeus feasted on ambrosia. " * 20,
    ],
)
def test_doubtful_answers_are_not_ruled_refusals(answer):
    assert not rule_refusal(answer)


def test_judge_decides_when_rules_cannot():
    judge = FakeJudge(Refusal=[{"refused": False, "reason": "gave an answer"}])
    result = evaluate_refusal("q", "Zeus ate ambrosia.", judge)
    assert result.refused is False and result.method == "judge"


def test_judge_error():
    judge = FakeJudge(Refusal=[JudgeError("bad")])
    assert evaluate_refusal("q", "Zeus ate ambrosia.", judge).status == "judge_error"
