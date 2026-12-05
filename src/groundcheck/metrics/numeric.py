"""Deterministic numeric-claim checking. No LLM involved."""

import re
from dataclasses import dataclass

from groundcheck.models import Context, NumberCheck, NumericFact, NumericResult

DEFAULT_TOLERANCE_PCT = 1.0

_MONTH = (
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?"
    r"|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
)
_DAY = r"(?:0?[1-9]|[12]\d|3[01])(?:st|nd|rd|th)?(?!\d)"

# Models like typographic hyphens and spaces, which would otherwise split dates apart.
_TYPOGRAPHY = str.maketrans(
    {c: "-" for c in "\u2010\u2011\u2012\u2013\u2212"} | {c: " " for c in "\u00a0\u2009\u202f"}
)

# "2.5 \u00d7 10\u2077" or "2.5 x 10^7" is one number, not two.
_SCIENTIFIC = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:\u00d7|\\times|x)\s*10"
    r"(?:\s*(?:\^|\*\*)\s*\{?([-+]?\d+)\}?|([\u207b\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+))"
)
_SUPERSCRIPT = str.maketrans(
    "\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079", "-0123456789"
)

# Digits that are labels rather than claims; removed before extraction.
_NOISE = [
    re.compile(r"\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?)?"),
    re.compile(rf"\b{_MONTH}\s+{_DAY}(?:,?\s+\d{{4}})?", re.IGNORECASE),
    re.compile(rf"\b{_DAY}\s+(?:of\s+)?{_MONTH}(?![a-z])(?:,?\s+\d{{4}})?", re.IGNORECASE),
    re.compile(r"\b\d+-(?:day|week|month|year)\b", re.IGNORECASE),
    re.compile(
        r"\b(?:page|document|doc|source|chunk|book)s?\s+\d+(?:\s*(?:,|and|&|-)\s*\d+)*\b",
        re.IGNORECASE,
    ),
    re.compile(r"\[\d+\]"),
    re.compile(r"\u3010[^\u3011]*\u3011"),  # gpt-oss citation markers
    re.compile(r"\b(?:lines?|ll\.)\s*\d+(?:\s*(?:,|and|-)\s*\d+)*\b", re.IGNORECASE),
    re.compile(r"(?m)^\s*\d{1,2}[.)](?=\s)"),
]

_NUMBER = re.compile(
    r"(?<![\w.])"
    r"(?P<sign>[-+−])?"
    r"(?P<currency>₹\s?|Rs\.?\s?|INR\s?)?"
    r"(?P<sign2>-)?"
    r"(?P<number>\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+)"
    r"(?P<exponent>[eE][-+]?\d+)?"
    r"(?!\d|(?:st|nd|rd|th|s)\b)"
    r"(?P<percent>\s?%|\s?per\s?cent(?:age)?\b)?"
    r"(?:\s?(?P<unit>crores?|lakhs?|million|billion|thousand)\b)?",
    re.IGNORECASE,
)

_UNITS = {"crore": 1e7, "lakh": 1e5, "million": 1e6, "billion": 1e9, "thousand": 1e3}


@dataclass(frozen=True)
class Number:
    raw: str
    value: float
    is_percent: bool = False


def extract_numbers(text: str, skip_years: bool = True) -> list[Number]:
    text = text.translate(_TYPOGRAPHY)
    text = _SCIENTIFIC.sub(lambda m: f"{m[1]}e{m[2] or m[3].translate(_SUPERSCRIPT)}", text)
    for pattern in _NOISE:
        text = pattern.sub(" ", text)
    numbers = []
    for match in _NUMBER.finditer(text):
        digits = match["number"].replace(",", "")
        value = float(digits + (match["exponent"] or ""))
        unit = (match["unit"] or "").lower().rstrip("s")
        bare = not (match["currency"] or match["percent"] or unit or "," in match["number"])
        if skip_years and bare and digits.isdigit() and 1900 <= value <= 2100:
            continue
        value *= _UNITS.get(unit, 1.0)
        if match["sign"] in ("-", "−") or match["sign2"]:
            value = -value
        numbers.append(Number(match[0].strip(), value, bool(match["percent"])))
    return numbers


def matches(number: Number, target: float, tolerance_pct: float = DEFAULT_TOLERANCE_PCT) -> bool:
    # A percentage may be stored as a fraction (daily_return 0.052 is written "5.2%").
    targets = [target, target * 100] if number.is_percent else [target]
    for candidate in targets:
        # "fell 5%" carries the sign in words, so unsigned numbers compare by magnitude.
        if number.value >= 0:
            candidate = abs(candidate)
        if abs(number.value - candidate) <= abs(candidate) * tolerance_pct / 100 + 1e-9:
            return True
    return False


def context_values(contexts: list[Context]) -> list[float]:
    values = []
    for context in contexts:
        text = context.numeric_text if context.numeric_text is not None else context.text
        values += [n.value for n in extract_numbers(text, skip_years=False)]
    return values


def answer_numbers(question: str, answer: str) -> list[Number]:
    """Numbers the answer asserts; ones merely repeated from the question are ignored."""
    asked = {abs(n.value) for n in extract_numbers(question, skip_years=False)}
    return [n for n in extract_numbers(answer) if abs(n.value) not in asked]


def check_numbers(
    question: str, answer: str, contexts: list[Context], facts: list[NumericFact] = ()
) -> list[NumberCheck]:
    pool = context_values(contexts)
    checks = []
    for number in answer_numbers(question, answer):
        matched = next(
            (
                f.name
                for f in facts
                if f.value is not None and matches(number, f.value, f.tolerance_pct)
            ),
            None,
        )
        if matched is None and any(matches(number, v) for v in pool):
            matched = "context"
        checks.append(
            NumberCheck(
                raw=number.raw, value=number.value, consistent=matched is not None, matched=matched
            )
        )
    return checks


def evaluate_numeric(
    question: str, answer: str, contexts: list[Context], facts: list[NumericFact]
) -> NumericResult | None:
    """None when there is nothing numeric to judge."""
    checks = check_numbers(question, answer, contexts, facts)
    if not checks and not facts:
        return None
    stated = extract_numbers(answer, skip_years=False)
    missing = [
        f.name
        for f in facts
        if f.value is None or not any(matches(n, f.value, f.tolerance_pct) for n in stated)
    ]
    return NumericResult(
        numbers=checks,
        facts_total=len(facts),
        facts_stated=len(facts) - len(missing),
        missing_facts=missing,
    )
