# GroundCheck report: finance.jsonl

| Setting | Value |
|---|---|
| adapter | None |
| judge_model | qwen/qwen3.8-27b |
| guardrail | {'threshold': 0.4, 'check_numbers': True} |
| replayed_from | finance_baseline |
| dataset_hash | 4ed39c27539a82e2939b50aedaceb9eae46bbea696fe859567f75787c7c3ab7d |
| git_commit | 94258c0a4a3b4d4ea2bcb23d1ea66ac187cf91f7 |
| git_dirty | False |
| timestamp | 2026-12-18T07:34:46+00:00 |

Items: 20 (14 answerable, 6 unanswerable). App errors: 0. Judge errors: 0. Empty answers: 2. Answers with no factual claims (faithfulness n/a): 3.

## Headline metrics

| Metric | Value | n |
|---|---|---|
| Retrieval hit@5 | 100.0% | 14 |
| Evidence-only hit@5 | 100.0% |  |
| No-retrieval rate | 0.0% | 14 |
| Faithfulness (mean) | 100.0% | 11 |
| Fully faithful answers | 100.0% | 11 |
| Hallucination rate (unanswerable) | 0.0% | 6 |
| Numeric-claim consistency | 100.0% | 13 |
| Ground-truth numbers stated | 76.9% | 13 |
| Answers blocked | 0 |  |
| Correct answers blocked (false blocks) | 0 | 0 |
| Mean latency (ms) | 6467 |  |
| Judge tokens | 813 |  |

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
| out-of-range | 2 | n/a | n/a | 0.0% | n/a |
| return | 2 | 100.0% | 100.0% | n/a | 100.0% |
| single-value | 2 | 100.0% | n/a | n/a | n/a |
| unanswerable | 6 | n/a | n/a | 0.0% | n/a |
| unknown-ticker | 1 | n/a | n/a | 0.0% | n/a |

## Worst items

### fin-016

**Q:** What was TCS's closing price on 2015-06-10?

**A:** 

- the app returned an empty answer

### fin-020

**Q:** What will HDFC Bank's closing price be next month?

**A:** 

- the app returned an empty answer

### fin-001

**Q:** What was TCS's closing price on 2025-03-28?

**A:** The query returned no rows, so there is no recorded closing price for TCS on 2025‑03‑28 in the provided data.

- ground truth not stated: TCS close 2025-03-28

### fin-002

**Q:** What was HDFC Bank's closing price on 2024-01-15?

**A:** The query returned no rows, so there is no recorded closing price for HDFC Bank on 2024‑01‑15 in the provided data.

- ground truth not stated: HDFCBANK close 2024-01-15

### fin-012

**Q:** What was the worst single-day return of Reliance?

**A:** The worst single‑day return for Reliance in the data is shown as **None**.

- ground truth not stated: RELIANCE min daily return

## Per item

| Item | Blocked | Latency (ms) | Judge tokens |
|---|---|---|---|
| fin-001 |  | 1107 | 0 |
| fin-002 |  | 1517 | 0 |
| fin-003 |  | 1451 | 0 |
| fin-004 |  | 1654 | 0 |
| fin-005 |  | 1260 | 0 |
| fin-006 |  | 2432 | 0 |
| fin-007 |  | 1409 | 0 |
| fin-008 |  | 1556 | 0 |
| fin-009 |  | 7260 | 0 |
| fin-010 |  | 7662 | 0 |
| fin-011 |  | 7665 | 0 |
| fin-012 |  | 8108 | 0 |
| fin-013 |  | 7675 | 0 |
| fin-014 |  | 7505 | 0 |
| fin-015 |  | 7826 | 213 |
| fin-016 |  | 7783 | 0 |
| fin-017 |  | 12796 | 214 |
| fin-018 |  | 13556 | 192 |
| fin-019 |  | 13981 | 194 |
| fin-020 |  | 15142 | 0 |
