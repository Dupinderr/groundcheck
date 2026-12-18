# GroundCheck report: finance.jsonl

| Setting | Value |
|---|---|
| adapter | adapters.finance_adapter:run |
| judge_model | qwen/qwen3.8-27b |
| guardrail | None |
| replayed_from | None |
| dataset_hash | 4ed39c27539a82e2939b50aedaceb9eae46bbea696fe859567f75787c7c3ab7d |
| git_commit | 4dadf4c80dee4a6b825447a2f689c8c8d7f8db63 |
| git_dirty | False |
| timestamp | 2026-12-18T07:43:43+00:00 |

Items: 20 (14 answerable, 6 unanswerable). App errors: 0. Judge errors: 0. Empty answers: 1. Answers with no factual claims (faithfulness n/a): 0.

## Headline metrics

| Metric | Value | n |
|---|---|---|
| Retrieval hit@5 | 100.0% | 14 |
| Evidence-only hit@5 | 100.0% |  |
| No-retrieval rate | 0.0% | 14 |
| Faithfulness (mean) | 100.0% | 14 |
| Fully faithful answers | 100.0% | 14 |
| Hallucination rate (unanswerable) | 0.0% | 6 |
| Numeric-claim consistency | 94.1% | 17 |
| Ground-truth numbers stated | 100.0% | 13 |
| Answers blocked | 0 |  |
| Correct answers blocked (false blocks) | 0 | 0 |
| Mean latency (ms) | 2058 |  |
| Judge tokens | 10211 |  |

## Per tag

| Tag | Items | hit@5 | Faithfulness | Hallucination | Numeric |
|---|---|---|---|---|---|
| aggregate | 5 | 100.0% | 100.0% | n/a | 100.0% |
| comparison | 2 | 100.0% | 100.0% | n/a | 100.0% |
| count | 2 | 100.0% | 100.0% | n/a | 100.0% |
| forecast | 1 | n/a | n/a | 0.0% | n/a |
| latest | 1 | 100.0% | 100.0% | n/a | 100.0% |
| missing-column | 2 | n/a | n/a | 0.0% | n/a |
| numeric | 13 | 100.0% | 100.0% | n/a | 100.0% |
| out-of-range | 2 | n/a | n/a | 0.0% | 0.0% |
| return | 2 | 100.0% | 100.0% | n/a | 100.0% |
| single-value | 2 | 100.0% | 100.0% | n/a | 100.0% |
| unanswerable | 6 | n/a | n/a | 0.0% | 0.0% |
| unknown-ticker | 1 | n/a | n/a | 0.0% | n/a |

## Worst items

### fin-016

**Q:** What was TCS's closing price on 2015-06-10?

**A:** 

- the app returned an empty answer

### fin-017

**Q:** What was Reliance's closing price on 2027-01-04?

**A:** The query returned no rows, so there is no recorded closing price for Reliance on 202

- inconsistent numbers: 202

## Inconsistent numbers

| Item | As written | Value |
|---|---|---|
| fin-017 | 202 | 202.0 |

## Per item

| Item | Blocked | Latency (ms) | Judge tokens |
|---|---|---|---|
| fin-001 |  | 1797 | 684 |
| fin-002 |  | 1607 | 668 |
| fin-003 |  | 1599 | 660 |
| fin-004 |  | 1863 | 673 |
| fin-005 |  | 2855 | 660 |
| fin-006 |  | 3013 | 707 |
| fin-007 |  | 1894 | 658 |
| fin-008 |  | 2792 | 537 |
| fin-009 |  | 1595 | 640 |
| fin-010 |  | 1717 | 785 |
| fin-011 |  | 1822 | 734 |
| fin-012 |  | 1779 | 911 |
| fin-013 |  | 1667 | 789 |
| fin-014 |  | 1909 | 647 |
| fin-015 |  | 1749 | 230 |
| fin-016 |  | 1727 | 0 |
| fin-017 |  | 1713 | 228 |
| fin-018 |  | 2216 | 0 |
| fin-019 |  | 2942 | 0 |
| fin-020 |  | 2904 | 0 |
