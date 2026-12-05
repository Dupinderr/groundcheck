"""Retrieval hit@5 by source name or evidence string."""

from groundcheck.models import Context, GoldenItem, RetrievalResult

TOP_K = 5


def _normalise(text: str) -> str:
    return " ".join(text.lower().split())


def evaluate_retrieval(
    item: GoldenItem, contexts: list[Context], k: int = TOP_K
) -> RetrievalResult | None:
    """None when the metric does not apply to this item."""
    if not item.answerable or not (item.expected_sources or item.evidence):
        return None
    sources = {_normalise(s) for s in item.expected_sources}
    evidence = [_normalise(e) for e in item.evidence if e.strip()]
    matched_rank, evidence_hit = None, False
    for rank, context in enumerate(contexts[:k], 1):
        found = any(e in _normalise(context.text) for e in evidence)
        evidence_hit = evidence_hit or found
        if matched_rank is None and (found or _normalise(context.source or "") in sources):
            matched_rank = rank
    return RetrievalResult(
        hit=matched_rank is not None,
        evidence_hit=evidence_hit if evidence else None,
        no_retrieval=not contexts,
        matched_rank=matched_rank,
    )
