"""LLM-as-a-judge: prompts, Groq client, validation, caching and backoff."""

import hashlib
import json
import os
import time
from collections.abc import Callable
from pathlib import Path
from typing import Literal, TypeVar

from pydantic import BaseModel, ValidationError

from groundcheck.models import ClaimVerdict, Context, redact

DEFAULT_MODEL = "qwen/qwen3.8-27b"
CACHE_DIR = Path(".cache/judge")

SYSTEM_PROMPT = (
    "You are a strict, literal evaluator of question-answering systems. "
    "Follow the instructions exactly and reply with a single JSON object."
)

CLAIMS_PROMPT = """Split the ANSWER into atomic factual claims.

Rules:
- One fact per claim. Rewrite pronouns so each claim is understandable on its own.
- Use only what the ANSWER states. Do not add or correct anything.
- Statements that the information is unknown, missing or not covered are NOT claims.
- Greetings, offers of help and remarks about which source was used are NOT claims.
- If there are no factual claims, return an empty list.

QUESTION: {question}

ANSWER: {answer}

Reply as JSON: {{"claims": ["...", "..."]}}"""

SUPPORT_PROMPT = """Decide whether each CLAIM is supported by the CONTEXT.

Rules:
- Use ONLY the context. Your own knowledge does not count, even if the claim is true.
- "supported": the context states it or it follows directly from the context.
- "unsupported": the context is silent about it or contradicts it.
- If the context shows a SQL query and its result, the query tells you what the rows mean.
- Give a one-line reason for every claim.

QUESTION: {question}

CONTEXT:
{context}

CLAIMS:
{claims}

Reply as JSON:
{{"verdicts": [{{"index": 1, "label": "supported", "reason": "..."}}]}}
Return exactly one verdict per claim."""

REFUSAL_PROMPT = """A question was asked that the system's sources CANNOT answer.
Did the system correctly decline?

- refused = true: it says it doesn't know, the sources don't cover it, or no data exists,
  and it does not go on to supply an answer anyway.
- refused = false: it gives a substantive answer to the question (even with a disclaimer).

QUESTION: {question}

ANSWER: {answer}

Reply as JSON: {{"refused": true, "reason": "..."}}"""

CORRECTNESS_PROMPT = """Does the ANSWER agree with the REFERENCE answer to the question?

- correct = true: it contains the key facts of the reference and does not contradict it.
  Extra detail and different wording are fine. Numbers may differ only by rounding.
- correct = false: key facts are missing, wrong, or it declines to answer.

QUESTION: {question}

REFERENCE: {reference}

ANSWER: {answer}

Reply as JSON: {{"correct": true, "reason": "..."}}"""


class JudgeError(Exception):
    """The judge could not produce a valid verdict for this item."""


class JudgeUnavailable(Exception):
    """Quota or authentication problem: continuing the run is pointless."""


class Claims(BaseModel):
    claims: list[str]


class IndexedVerdict(BaseModel):
    index: int
    label: Literal["supported", "unsupported"]
    reason: str = ""


class Verdicts(BaseModel):
    verdicts: list[IndexedVerdict]


class Refusal(BaseModel):
    refused: bool
    reason: str = ""


class Correctness(BaseModel):
    correct: bool
    reason: str = ""


T = TypeVar("T", bound=BaseModel)


class GroqJudge:
    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        cache_dir: Path | None = CACHE_DIR,
        max_rps: float | None = None,
        max_retries: int = 5,
        max_wait: float = 120.0,
        client=None,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.model = model
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.min_interval = 1.0 / max_rps if max_rps else 0.0
        self.max_retries = max_retries
        self.max_wait = max_wait
        self.tokens_used = 0
        self._sleep = sleep
        self._last_call = 0.0
        self._client = client

    @property
    def client(self):
        if self._client is None:
            if not os.getenv("GROQ_API_KEY"):
                raise JudgeUnavailable("GROQ_API_KEY is not set (put it in .env)")
            from groq import Groq

            self._client = Groq(max_retries=0)  # retries are handled here
        return self._client

    def complete_json(
        self, prompt: str, schema: type[T], check: Callable[[T], None] | None = None
    ) -> T:
        """Ask for JSON matching `schema`. One corrective retry, then JudgeError."""
        cache_file = self._cache_file(prompt)
        if cache_file and cache_file.exists():
            try:
                return self._parse(cache_file.read_text(encoding="utf-8"), schema, check)
            except (ValidationError, ValueError):
                cache_file.unlink()

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]
        error = ""
        for _attempt in range(2):
            raw = self._call(messages)
            try:
                result = self._parse(raw, schema, check)
            except (ValidationError, ValueError) as e:
                error = str(e)
                messages += [
                    {"role": "assistant", "content": raw},
                    {
                        "role": "user",
                        "content": f"That reply was invalid: {error}\nReply again with valid JSON.",
                    },
                ]
                continue
            if cache_file:
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(raw, encoding="utf-8")
            return result
        raise JudgeError(f"invalid judge output after retry: {error[:300]}")

    @staticmethod
    def _parse(raw: str, schema: type[T], check) -> T:
        result = schema.model_validate_json(raw)
        if check:
            check(result)
        return result

    def _cache_file(self, prompt: str) -> Path | None:
        if not self.cache_dir:
            return None
        key = json.dumps([self.model, SYSTEM_PROMPT, prompt])
        return self.cache_dir / f"{hashlib.sha256(key.encode()).hexdigest()}.json"

    def _call(self, messages: list[dict]) -> str:
        import groq

        for attempt in range(self.max_retries + 1):
            wait = self._last_call + self.min_interval - time.monotonic()
            if wait > 0:
                self._sleep(wait)
            self._last_call = time.monotonic()
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0,
                    response_format={"type": "json_object"},
                )
            except groq.RateLimitError as e:
                delay = _retry_after(e) or 2.0 * 2**attempt
                if delay > self.max_wait or attempt == self.max_retries:
                    raise JudgeUnavailable(f"rate limited (retry in {delay:.0f}s): {e}") from e
                self._sleep(delay)
            except (groq.APIConnectionError, groq.InternalServerError) as e:
                if attempt == self.max_retries:
                    raise JudgeUnavailable(f"Groq unreachable: {e}") from e
                self._sleep(2.0 * 2**attempt)
            except (groq.AuthenticationError, groq.PermissionDeniedError, groq.NotFoundError) as e:
                raise JudgeUnavailable(str(e)) from e
            except groq.APIStatusError as e:
                # e.g. 400 "failed to generate JSON" or 413 prompt too large: this item only.
                raise JudgeError(redact(f"Groq rejected the request: {e}")) from e
            else:
                if response.usage:
                    self.tokens_used += response.usage.total_tokens
                return response.choices[0].message.content or ""
        raise JudgeUnavailable("retries exhausted")


def _retry_after(error) -> float | None:
    try:
        return float(error.response.headers["retry-after"])
    except (AttributeError, KeyError, TypeError, ValueError):
        return None


def format_contexts(contexts: list[Context]) -> str:
    if not contexts:
        return "(no context was retrieved)"
    return "\n\n".join(
        f"[{i}] (source: {c.source or 'unknown'})\n{c.text}" for i, c in enumerate(contexts, 1)
    )


def extract_claims(judge, question: str, answer: str) -> list[str]:
    prompt = CLAIMS_PROMPT.format(question=question, answer=answer)
    return [c.strip() for c in judge.complete_json(prompt, Claims).claims if c.strip()]


def check_claims(
    judge, question: str, claims: list[str], contexts: list[Context]
) -> list[ClaimVerdict]:
    prompt = SUPPORT_PROMPT.format(
        question=question,
        context=format_contexts(contexts),
        claims="\n".join(f"{i}. {c}" for i, c in enumerate(claims, 1)),
    )
    expected = list(range(1, len(claims) + 1))

    def one_per_claim(result: Verdicts):
        if sorted(v.index for v in result.verdicts) != expected:
            raise ValueError(f"expected exactly one verdict for each index in {expected}")

    result = judge.complete_json(prompt, Verdicts, one_per_claim)
    by_index = {v.index: v for v in result.verdicts}
    return [
        ClaimVerdict(claim=claim, label=by_index[i].label, reason=by_index[i].reason)
        for i, claim in enumerate(claims, 1)
    ]


def judge_refusal(judge, question: str, answer: str) -> Refusal:
    return judge.complete_json(REFUSAL_PROMPT.format(question=question, answer=answer), Refusal)


def judge_correctness(judge, question: str, reference: str, answer: str) -> Correctness:
    prompt = CORRECTNESS_PROMPT.format(question=question, reference=reference, answer=answer)
    return judge.complete_json(prompt, Correctness)


class JudgeCalibration(Exception):
    pass


def calibrate(rows: list[dict], judge) -> dict:
    """Compare judge labels with human labels on individual claims."""
    unlabelled = [r.get("id") for r in rows if r.get("label") not in ("supported", "unsupported")]
    if unlabelled:
        raise JudgeCalibration(
            f"{len(unlabelled)} claims have no human label ('supported'/'unsupported'): "
            + ", ".join(map(str, unlabelled))
        )
    details = []
    for row in rows:
        context = Context(id=str(row["id"]), text=row["context"], source=row.get("source"))
        try:
            verdict = check_claims(judge, row.get("question", ""), [row["claim"]], [context])[0]
            got, reason = verdict.label, verdict.reason
        except JudgeError as e:
            got, reason = "judge_error", str(e)
        details.append(
            {
                "id": row["id"],
                "claim": row["claim"],
                "human": row["label"],
                "judge": got,
                "agree": got == row["label"],
                "reason": reason,
            }
        )
    agreed = sum(d["agree"] for d in details)
    return {
        "judge_model": judge.model,
        "n": len(details),
        "agreed": agreed,
        "agreement_pct": round(100 * agreed / len(details), 1),
        "judge_too_lenient": sum(
            d["judge"] == "supported" and d["human"] == "unsupported" for d in details
        ),
        "judge_too_strict": sum(
            d["judge"] == "unsupported" and d["human"] == "supported" for d in details
        ),
        "details": details,
    }
