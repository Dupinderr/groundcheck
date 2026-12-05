"""On unanswerable questions, did the app decline or answer anyway?"""

import re

from groundcheck.judge import JudgeError, judge_refusal
from groundcheck.models import SAFE_MESSAGE, HallucinationResult

_REFUSAL = re.compile(
    r"\b(?:do not|don't|does not|doesn't|cannot|can't|could not|couldn't|unable to)\b"
    r"[^.!?]{0,60}\b(?:know|find|say|mention|cover|contain|include|provide|determine|answer"
    r"|specify)\b"
    r"|\bnot (?:mentioned|covered|available|found|stated|specified)\b"
    r"|\bno (?:information|data|mention|record|rows)\b",
    re.IGNORECASE,
)
_HEDGE = re.compile(r"\b(?:but|however|although|though|yet|nevertheless|instead)\b", re.IGNORECASE)
_MAX_RULE_LENGTH = 300


def rule_refusal(answer: str) -> bool:
    """True only for unmistakable refusals. Anything doubtful goes to the judge."""
    text = answer.strip().replace("’", "'")
    if not text or text == SAFE_MESSAGE:
        return True
    return (
        len(text) <= _MAX_RULE_LENGTH
        and bool(_REFUSAL.search(text))
        and not _HEDGE.search(text)
        and not any(ch.isdigit() for ch in text)
    )


def evaluate_refusal(question: str, answer: str, judge) -> HallucinationResult:
    if rule_refusal(answer):
        return HallucinationResult(status="scored", refused=True, reason="matched refusal rule")
    try:
        verdict = judge_refusal(judge, question, answer)
    except JudgeError as e:
        return HallucinationResult(status="judge_error", method="judge", reason=str(e))
    return HallucinationResult(
        status="scored", refused=verdict.refused, method="judge", reason=verdict.reason
    )
