"""Claim-level faithfulness: is each claim in the answer supported by the contexts?"""

from groundcheck.judge import JudgeError, check_claims, extract_claims
from groundcheck.models import SAFE_MESSAGE, ClaimVerdict, Context, FaithfulnessResult


def evaluate_faithfulness(
    question: str, answer: str, contexts: list[Context], judge
) -> FaithfulnessResult:
    if not answer.strip() or answer.strip() == SAFE_MESSAGE:
        return FaithfulnessResult(status="n/a")
    try:
        claims = extract_claims(judge, question, answer)
        if not claims:
            return FaithfulnessResult(status="n/a")
        if not contexts:
            verdicts = [
                ClaimVerdict(claim=c, label="unsupported", reason="no context was retrieved")
                for c in claims
            ]
        else:
            verdicts = check_claims(judge, question, claims, contexts)
    except JudgeError as e:
        return FaithfulnessResult(status="judge_error", error=str(e))
    supported = sum(v.label == "supported" for v in verdicts)
    return FaithfulnessResult(status="scored", score=supported / len(verdicts), claims=verdicts)
