# File-by-file walkthrough

Why each file exists, and the decision in it you should be able to defend.

## Core (`src/groundcheck/`)

**`models.py`** — every shape that crosses a boundary. Pydantic rejects unknown dataset fields,
so a typo such as `evidnce` fails loudly instead of silently dropping a check.
`Context.numeric_text` separates "what the judge reads" from "what counts as a data value".

**`dataset.py`** — loads JSONL and reports *all* problems at once with line numbers. The file
hash goes into `config.json` so two runs can be checked for using the same questions.

**`adapter.py`** — the whole integration contract is `str -> AppResponse`. A "module:function"
string keeps GroundCheck free of any registry or plugin system.

**`judge.py`** — prompts, Groq client and calibration. Replies are validated, retried once with
the error, then recorded as `judge_error`. Only valid replies are cached, keyed by model and
prompt. A long rate-limit wait raises `JudgeUnavailable` and stops the run, because carrying on
would mark every remaining item as failed.

**`metrics/retrieval.py`** — plain string matching: cheap, deterministic, and easy to explain.
The weakness is leniency, hence the extra evidence-only figure.

**`metrics/faithfulness.py`** — two judge steps (split, then verify) so each claim gets its own
verdict and reason. "Faithful" means supported by the context, not true.

**`metrics/hallucination.py`** — rules only ever say "this is clearly a refusal". Anything with
a number, a "but", or great length goes to the judge, so the shortcut cannot hide a
hallucination behind a disclaimer.

**`metrics/numeric.py`** — no LLM, because numbers can be compared exactly. Most of the code is
about what is *not* a claim (dates, years, "14-day"). It never needs the judge to map numbers to
facts: a number is checked against all facts and context values, and missed facts are reported.

**`guardrail.py`** — reuses the faithfulness function, so the thing measured and the thing
enforced cannot drift apart. It fails closed. Note the consequence: guarded faithfulness is
high partly by construction, so judge the guardrail by hallucination rate *and* false blocks.

**`runner.py`** — writes each result as soon as it exists (free-tier runs get interrupted).
`--replay` applies the guardrail to the baseline's answers, giving a paired comparison.

**`report.py`** — all aggregation in one place; rates are computed only over items where the
metric applies, and every table shows that `n`.

**`cli.py`** — thin: parse options, call the functions above, print.

## Adapters

**`_bridge.py` and `workers/`** — each app runs in its own virtualenv in a long-lived
subprocess, because their pinned dependencies conflict. The mythology worker wraps
`similarity_search` to see exactly which chunks the agent retrieved, without editing the app;
if the agent never calls the tool, the context list is empty. The finance worker calls the
existing `query_financial_data`, so that repo needed no change.

**`fake_adapter.py`** — canned answers including deliberate mistakes, for CI and demos.

## Scripts, data, CI

**`scripts/fill_numeric_facts.py`** — runs your SQL on a read-only connection; ground truth
comes from the database only.

**`scripts/check_evidence.py`** — proves each evidence string really occurs in the books.

**`scripts/label_claims.py`** — asks you for each verdict and saves as you go. The labels
must be human, or the agreement figure means nothing.

**`datasets/fixture.jsonl`** — ten items matching the pretend app.

**`.github/workflows/`** — `ci.yml` needs no secrets; `eval.yml` runs only when you start it.

**`tests/`** — `FakeJudge` scripts verdicts, `FakeGroq` scripts raw API replies, and the bridge
test starts a real subprocess against a stand-in app.

## Questions to practise

- Why can an answer be 100% faithful and still wrong?
- Why is a refusal `n/a` for faithfulness instead of 1.0?
- Lowering the threshold from 0.8 to 0.5: what happens to false blocks and to hallucinations?
- Why replay baseline answers instead of calling the app twice?
- Why might a judge favour an app that uses a related model, and how would you test that?
