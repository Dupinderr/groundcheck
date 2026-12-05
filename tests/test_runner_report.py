import json

import pytest

from groundcheck.judge import JudgeUnavailable
from groundcheck.models import AppResponse
from groundcheck.report import compare_runs, summarize, write_report
from groundcheck.runner import load_results, replay_adapter, run_dataset
from tests.conftest import FakeJudge, claims, make_item, verdicts

ITEMS = [
    make_item(id="good", evidence=["clew"], tags=["factual"]),
    make_item(id="bad", answerable=False, question="Breakfast?", tags=["unanswerable"]),
]
CONFIG = {"dataset": "d.jsonl", "dataset_hash": "h", "adapter": "a:b", "judge_model": "fake-judge"}


@pytest.fixture
def responses(context):
    answers = {"good": "Ariadne.", "bad": "Zeus ate cake."}
    return lambda item: AppResponse(answer=answers[item.id], contexts=[context])


def test_before_after_with_replay(tmp_path, responses):
    base, guarded = tmp_path / "base", tmp_path / "guarded"
    judge = FakeJudge(
        Claims=[claims("a")],
        Verdicts=[verdicts("supported")],
        Refusal=[{"refused": False, "reason": "answered"}],
    )
    run_dataset(ITEMS, responses, base, {**CONFIG, "guardrail": None}, judge)
    assert summarize(load_results(base)).hallucination_rate == 1.0

    # Guarded: the good answer is (wrongly) blocked, the invented one is blocked too.
    judge = FakeJudge(
        Claims=[claims("a"), claims("b")],
        Verdicts=[verdicts("unsupported"), verdicts("unsupported")],
        Correctness=[{"correct": True, "reason": "matches"}],
    )
    guard = {"threshold": 0.8, "check_numbers": True}
    config = {**CONFIG, "guardrail": guard, "replayed_from": "base"}
    run_dataset(ITEMS, replay_adapter(base), guarded, config, judge, guard)
    summary = write_report(guarded)
    assert summary.blocked == 2 and summary.false_blocks == 1
    assert summary.hallucination_rate == 0.0 and summary.faithfulness_n == 0

    _, markdown = compare_runs(base, guarded)
    assert "FALSE BLOCK" in markdown and "False blocks: good" in markdown
    assert "replayed" in markdown
    report = (guarded / "report.md").read_text()
    assert "## Headline metrics" in report and "## Per tag" in report


def test_app_errors_are_recorded(tmp_path):
    def explode(item):
        raise ConnectionError("down")

    results = run_dataset(ITEMS, explode, tmp_path, CONFIG)
    summary = summarize(results)
    assert summary.app_errors == 2 and summary.hit_at_5 is None


def test_empty_answers_are_surfaced(tmp_path):
    run_dataset(ITEMS, lambda item: AppResponse(answer="  "), tmp_path, CONFIG)
    assert write_report(tmp_path).empty_answers == 2
    assert "empty answer" in (tmp_path / "report.md").read_text()


def test_account_ids_are_redacted(tmp_path):
    def explode(item):
        raise RuntimeError("limit hit in organization `org_01abcXYZ`")

    results = run_dataset(ITEMS, explode, tmp_path, CONFIG)
    assert "org_01abcXYZ" not in results[0].app_error
    assert "org_[redacted]" in results[0].app_error


def test_interrupted_run_can_resume(tmp_path, responses):
    class OutOfQuota(FakeJudge):
        def complete_json(self, prompt, schema, check=None):
            if schema.__name__ == "Refusal":
                raise JudgeUnavailable("daily limit")
            return super().complete_json(prompt, schema, check)

    first = OutOfQuota(Claims=[claims("a")], Verdicts=[verdicts("supported")])
    with pytest.raises(JudgeUnavailable):
        run_dataset(ITEMS, responses, tmp_path, CONFIG, first)
    assert json.loads((tmp_path / "config.json").read_text())["complete"] is False

    second = FakeJudge(Refusal=[{"refused": True}])
    results = run_dataset(ITEMS, responses, tmp_path, CONFIG, second, resume=True)
    assert [r.id for r in results] == ["good", "bad"]
    assert json.loads((tmp_path / "config.json").read_text())["complete"] is True
    with pytest.raises(ValueError, match="cannot resume"):
        run_dataset(ITEMS, responses, tmp_path, {**CONFIG, "adapter": "z:z"}, resume=True)
