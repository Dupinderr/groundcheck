# Before / after: finance_baseline vs finance_guarded_t04

Compared on 20 items answered in both runs (0 excluded). The after run replayed the before run's app answers.

| Metric | Before | After | Delta | n (before / after) |
|---|---|---|---|---|
| Retrieval hit@5 | 100.0% | 100.0% | +0.0 pts | 14 / 14 |
| Evidence-only hit@5 | 100.0% | 100.0% | +0.0 pts |  |
| No-retrieval rate | 0.0% | 0.0% | +0.0 pts | 14 / 14 |
| Faithfulness (mean) | 100.0% | 100.0% | +0.0 pts | 11 / 11 |
| Fully faithful answers | 100.0% | 100.0% | +0.0 pts | 11 / 11 |
| Hallucination rate (unanswerable) | 0.0% | 0.0% | +0.0 pts | 6 / 6 |
| Numeric-claim consistency | 100.0% | 100.0% | +0.0 pts | 13 / 13 |
| Ground-truth numbers stated | 76.9% | 76.9% | +0.0 pts | 13 / 13 |
| Answers blocked | 0 | 0 | +0 |  |
| Correct answers blocked (false blocks) | 0 | 0 | +0 | 0 / 0 |
| Mean latency (ms) | 5701 | 6467 | +766 |  |
| Judge tokens | 8734 | 813 | -7921 |  |

Faithfulness after the guardrail covers only delivered answers: a blocked answer makes no claims, so check the n column.

## Blocked answers

Nothing was blocked.

## Summary of the trade-off

- Blocked: 0
- False blocks: none
- Unanswerable questions still answered: none
