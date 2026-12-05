import pytest

from groundcheck.metrics.numeric import Number, evaluate_numeric, extract_numbers, matches
from groundcheck.models import Context, NumericFact


def values(text):
    return [n.value for n in extract_numbers(text)]


@pytest.mark.parametrize(
    "text, expected",
    [
        ("closed at ₹3,612.40", [3612.4]),
        ("Rs. 1,23,456 and INR 99", [123456.0, 99.0]),
        ("rose 5.25%", [5.25]),
        ("2.5 crore shares, 3 lakh trades, 1.2 million", [2.5e7, 3e5, 1.2e6]),
        ("a return of -0.052", [-0.052]),
        ("1.5e-05", [1.5e-05]),
        ("2.003720 \u00d7 10\u2077", [20037200.0]),
        ("1.5 x 10^-3 and 2 \\times 10^{4}", [0.0015, 20000.0]),
        ("a range of 100-200", [100.0, 200.0]),
        ("It was 1234.", [1234.0]),
    ],
)
def test_extraction(text, expected):
    assert values(text) == pytest.approx(expected)


@pytest.mark.parametrize(
    "text",
    [
        "on 2025-03-28",
        "on 2025-03-28 00:00:00.000000",
        "on March 28, 2025",
        "on the 28th of March 2025",
        "in 2024",
        "the 14-day RSI and ma_30 and rsi_14",
        "see page 3 of Document 2 [1]",
        "Documents 1, 2 and 4",
        "pleasing sound\u30103\u3011\u30101\u2020Document 1\u3011",
        "see lines 39\u201161 and (ll. 109-120)",
        "on 2025\u201103\u201128",
        "on 28\u202fMarch\u00a02025",
        "the 14\u2011day RSI",
        "the 3rd labour in the 1990s",
        "1. Zeus\n2. Hera",
    ],
)
def test_labels_and_dates_are_not_claims(text):
    assert values(text) == []


def test_a_price_that_looks_like_a_year_is_kept_when_marked():
    assert values("₹2000 or 2,050") == [2000.0, 2050.0]


def test_tolerance_boundaries():
    assert matches(Number("101", 101.0), 100.0, 1.0)
    assert not matches(Number("101.01", 101.01), 100.0, 1.0)
    assert matches(Number("99", 99.0), 100.0, 1.0)
    assert not matches(Number("1", 1.0), 0.0)
    assert matches(Number("0", 0.0), 0.0)


def test_percent_matches_fraction_only_when_written_as_percent():
    assert matches(Number("5.2%", 5.2, True), 0.052)
    assert not matches(Number("5.2", 5.2), 0.052)


def test_sign():
    assert matches(Number("5", 5.0), -5.0)  # "fell 5"
    assert not matches(Number("-5", -5.0), 5.0)


def rows(text):
    return Context(id="sql_result", text="SQL: SELECT 999 FROM t\n" + text, numeric_text=text)


def test_consistency_against_facts_and_rows():
    facts = [NumericFact(name="close", value=3612.4)]
    answer = "TCS closed at ₹3,612 with volume 500, not 999."
    result = evaluate_numeric("TCS?", answer, [rows("volume\n500")], facts)
    assert [n.matched for n in result.numbers] == ["close", "context", None]  # SQL literal ignored
    assert result.facts_stated == 1


def test_numbers_repeated_from_the_question_are_ignored():
    result = evaluate_numeric("Top 5 days above 3000?", "The top 5 were above 3,000.", [], [])
    assert result is None


def test_missing_fact_is_listed():
    result = evaluate_numeric("q", "I don't know.", [], [NumericFact(name="close", value=10)])
    assert result.numbers == [] and result.missing_facts == ["close"]


def test_numbers_without_any_context_are_inconsistent():
    result = evaluate_numeric("q", "It was 42.", [], [])
    assert result.numbers[0].consistent is False


def test_nothing_numeric():
    assert evaluate_numeric("q", "Ariadne.", [], []) is None
