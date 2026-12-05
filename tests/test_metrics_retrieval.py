from groundcheck.metrics.retrieval import evaluate_retrieval
from groundcheck.models import Context
from tests.conftest import make_item


def filler(n):
    return [Context(id=str(i), source="other.txt", text="nothing") for i in range(n)]


def test_hit_by_source(context):
    result = evaluate_retrieval(make_item(expected_sources=["odyssey.txt"]), [context])
    assert result.hit and result.matched_rank == 1 and result.evidence_hit is None


def test_hit_by_evidence_ignores_case_and_whitespace(context):
    result = evaluate_retrieval(make_item(evidence=["CLEW of\nthread"]), [context])
    assert result.hit and result.evidence_hit


def test_source_hit_without_evidence_hit(context):
    item = make_item(expected_sources=["odyssey.txt"], evidence=["minotaur"])
    result = evaluate_retrieval(item, [context])
    assert result.hit and result.evidence_hit is False


def test_only_top_five_count(context):
    item = make_item(evidence=["clew"])
    assert evaluate_retrieval(item, filler(4) + [context]).matched_rank == 5
    assert not evaluate_retrieval(item, filler(5) + [context]).hit


def test_no_contexts_is_a_miss():
    result = evaluate_retrieval(make_item(evidence=["clew"]), [])
    assert not result.hit and result.no_retrieval


def test_not_applicable():
    assert evaluate_retrieval(make_item(), []) is None
    assert evaluate_retrieval(make_item(answerable=False, evidence=["x"]), []) is None
