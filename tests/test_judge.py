import groq
import httpx
import pytest

from groundcheck.judge import (
    Claims,
    GroqJudge,
    JudgeCalibration,
    JudgeError,
    JudgeUnavailable,
    calibrate,
    check_claims,
)
from tests.conftest import FakeGroq, FakeJudge, verdicts


def make(client, tmp_path=None, **kwargs):
    kwargs.setdefault("sleep", lambda seconds: None)
    return GroqJudge(client=client, cache_dir=tmp_path, **kwargs)


def rate_limit(retry_after):
    response = httpx.Response(
        429,
        headers={"retry-after": str(retry_after)},
        request=httpx.Request("POST", "https://example.test"),
    )
    return groq.RateLimitError("slow down", response=response, body=None)


def test_valid_reply_is_cached(tmp_path):
    client = FakeGroq({"claims": ["a"]})
    assert make(client, tmp_path).complete_json("p", Claims).claims == ["a"]
    assert client.calls[0]["temperature"] == 0
    again = make(FakeGroq(), tmp_path)
    assert again.complete_json("p", Claims).claims == ["a"]
    assert again.tokens_used == 0


def test_cache_is_keyed_by_model(tmp_path):
    make(FakeGroq({"claims": ["a"]}), tmp_path).complete_json("p", Claims)
    other = make(FakeGroq({"claims": ["b"]}), tmp_path, model="other")
    assert other.complete_json("p", Claims).claims == ["b"]


def test_bad_json_is_retried_with_the_error():
    client = FakeGroq("not json", {"claims": []})
    judge = make(client)
    assert judge.complete_json("p", Claims).claims == []
    assert "invalid" in client.calls[1]["messages"][-1]["content"]
    assert judge.tokens_used == 14


def test_bad_json_twice_raises_and_is_not_cached(tmp_path):
    with pytest.raises(JudgeError):
        make(FakeGroq("x", '{"wrong": 1}'), tmp_path).complete_json("p", Claims)
    assert not list(tmp_path.iterdir())


def test_missing_verdict_triggers_retry(context):
    client = FakeGroq(verdicts("supported"), verdicts("supported", "unsupported"))
    result = check_claims(make(client), "q", ["a", "b"], [context])
    assert [v.label for v in result] == ["supported", "unsupported"]
    assert len(client.calls) == 2


def test_backoff_honours_retry_after():
    waits = []
    judge = make(FakeGroq(rate_limit(3), {"claims": []}), sleep=waits.append)
    judge.complete_json("p", Claims)
    assert waits == [3.0]


def test_long_rate_limit_stops_the_run():
    with pytest.raises(JudgeUnavailable):
        make(FakeGroq(rate_limit(5000))).complete_json("p", Claims)


def test_max_rps_spaces_requests():
    waits = []
    judge = make(FakeGroq({"claims": []}, {"claims": []}), max_rps=0.5, sleep=waits.append)
    judge.complete_json("one", Claims)
    judge.complete_json("two", Claims)
    assert len(waits) == 1 and 0 < waits[0] <= 2.0


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(JudgeUnavailable, match="GROQ_API_KEY"):
        GroqJudge(cache_dir=None).complete_json("p", Claims)


ROWS = [
    {"id": 1, "claim": "a", "context": "a", "label": "supported"},
    {"id": 2, "claim": "b", "context": "a", "label": "unsupported"},
]


def test_calibrate_reports_agreement():
    judge = FakeJudge(Verdicts=[verdicts("supported"), verdicts("supported")])
    result = calibrate(ROWS, judge)
    assert result["agreement_pct"] == 50.0
    assert result["judge_too_lenient"] == 1 and result["judge_too_strict"] == 0


def test_calibrate_refuses_unlabelled_claims():
    with pytest.raises(JudgeCalibration, match="no human label"):
        calibrate([{**ROWS[0], "label": None}], FakeJudge())
