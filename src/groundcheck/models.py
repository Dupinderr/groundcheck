"""Every data shape that crosses a module boundary."""

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

SAFE_MESSAGE = "I couldn't find enough support in the sources to answer this reliably."


def redact(text: str) -> str:
    """Provider errors quote account identifiers, and run folders get committed."""
    return re.sub(r"\borg_[A-Za-z0-9]+", "org_[redacted]", text)


class NumericFact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    value: float | None = None
    tolerance_pct: float = Field(1.0, ge=0)
    sql: str | None = None  # how `value` was obtained (scripts/fill_numeric_facts.py)


class GoldenItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    app: str = Field(min_length=1)
    question: str = Field(min_length=1)
    answerable: bool
    reference_answer: str | None = None
    expected_sources: list[str] = []
    evidence: list[str] = []
    numeric_facts: list[NumericFact] = []
    tags: list[str] = []

    @model_validator(mode="after")
    def check_answerability(self):
        if self.answerable and not self.reference_answer:
            raise ValueError("answerable items need a reference_answer")
        if not self.answerable and self.reference_answer:
            raise ValueError("unanswerable items must not have a reference_answer")
        if not self.answerable and self.numeric_facts:
            raise ValueError("unanswerable items must not have numeric_facts")
        return self


class Context(BaseModel):
    id: str
    text: str
    source: str | None = None
    # Set when `text` holds more than data (e.g. SQL + rows): numbers in the answer
    # are then matched against this only, so literals in the SQL don't count as facts.
    numeric_text: str | None = None


class AppResponse(BaseModel):
    answer: str
    contexts: list[Context] = []  # in rank order
    latency_ms: float | None = None
    meta: dict[str, Any] = {}


class RetrievalResult(BaseModel):
    hit: bool
    evidence_hit: bool | None = None  # stricter: an evidence string was found
    no_retrieval: bool
    matched_rank: int | None = None


class ClaimVerdict(BaseModel):
    claim: str
    label: Literal["supported", "unsupported"]
    reason: str = ""


class FaithfulnessResult(BaseModel):
    status: Literal["scored", "n/a", "judge_error"]
    score: float | None = None
    claims: list[ClaimVerdict] = []
    error: str | None = None


class HallucinationResult(BaseModel):
    status: Literal["scored", "judge_error"]
    refused: bool | None = None
    method: Literal["rule", "judge"] = "rule"
    reason: str = ""


class NumberCheck(BaseModel):
    raw: str
    value: float
    consistent: bool
    matched: str | None = None  # fact name, or "context"


class NumericResult(BaseModel):
    numbers: list[NumberCheck] = []
    facts_total: int = 0
    facts_stated: int = 0
    missing_facts: list[str] = []


class BlockCheck(BaseModel):
    """Was a blocked answer actually correct (a false block)?"""

    status: Literal["scored", "judge_error"]
    original_correct: bool | None = None
    reason: str = ""


class ItemResult(BaseModel):
    id: str
    app: str
    question: str
    answerable: bool
    tags: list[str] = []
    reference_answer: str | None = None
    answer: str = ""
    contexts: list[Context] = []
    latency_ms: float | None = None
    meta: dict[str, Any] = {}
    app_error: str | None = None
    retrieval: RetrievalResult | None = None
    faithfulness: FaithfulnessResult | None = None
    hallucination: HallucinationResult | None = None
    numeric: NumericResult | None = None
    block_check: BlockCheck | None = None
    judge_tokens: int = 0

    @property
    def blocked(self) -> bool:
        return bool(self.meta.get("guardrail", {}).get("blocked"))


class RunSummary(BaseModel):
    n_items: int
    n_answerable: int
    n_unanswerable: int
    app_errors: int
    empty_answers: int
    judge_errors: int
    hit_at_5: float | None
    evidence_hit_at_5: float | None
    no_retrieval_rate: float | None
    retrieval_n: int
    faithfulness_mean: float | None
    fully_faithful_rate: float | None
    faithfulness_n: int
    faithfulness_na: int
    hallucination_rate: float | None
    hallucination_n: int
    numeric_consistency: float | None
    numbers_n: int
    facts_stated_rate: float | None
    facts_n: int
    blocked: int
    blocked_answerable: int
    blocked_unanswerable: int
    false_blocks: int
    avg_latency_ms: float | None
    judge_tokens: int
