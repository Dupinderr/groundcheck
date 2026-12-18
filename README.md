# GroundCheck

[![CI](https://github.com/Dupinderr/groundcheck/actions/workflows/ci.yml/badge.svg)](https://github.com/Dupinderr/groundcheck/actions/workflows/ci.yml)

A RAG app sounds just as confident when it invents an answer as when it reads one from its
sources, so "it looked right when I tried it" is not evidence. GroundCheck is a small Python
CLI that scores any RAG application against a golden dataset (retrieval, faithfulness,
hallucination and numeric accuracy), independent of the app's framework, and adds a grounding
guardrail that blocks answers the retrieved context does not support. An app plugs in through
one function.

## How it fits together

```mermaid
flowchart LR
    D[(golden dataset<br/>JSONL)] --> R[runner]
    R -->|question| A[adapter]
    A --> APP[your RAG app]
    APP -->|answer + contexts| A
    A --> G{guardrail<br/>optional}
    G --> M[metrics]
    J[LLM judge<br/>Groq + disk cache] --- G
    J --- M
    M --> O[(results.jsonl<br/>summary.json<br/>report.md)]
    O --> C[compare<br/>before / after]
```

## Quickstart

Needs Python 3.11+.

```bash
git clone https://github.com/Dupinderr/groundcheck && cd groundcheck
```

```bash
python3 -m venv venv && source venv/bin/activate && pip install -e ".[dev]"
```

Try it with no API key, using a built-in pretend app:

```bash
groundcheck validate datasets/fixture.jsonl
```

```bash
groundcheck run --dataset datasets/fixture.jsonl --adapter adapters.fake_adapter:run --out /tmp/gc_demo --no-judge
```

With a free [Groq](https://console.groq.com/keys) key, copy the settings file and set
`GROQ_API_KEY` in it:

```bash
cp .env.example .env
```

```bash
groundcheck run --dataset datasets/fixture.jsonl --adapter adapters.fake_adapter:run --out reports/demo_baseline
```

```bash
groundcheck run --dataset datasets/fixture.jsonl --replay reports/demo_baseline --guardrail --out reports/demo_guarded
```

```bash
groundcheck compare reports/demo_baseline reports/demo_guarded
```

## Commands

| Command | What it does |
|---|---|
| `validate DATASET` | Checks schema, unique ids, answerability rules |
| `run --dataset D --adapter m:f --out DIR` | Calls the app and scores every item |
| `run ... --guardrail [--threshold 0.8]` | Same, with the guardrail on |
| `run ... --replay DIR` | Reuses the app answers of an earlier run instead of calling the app |
| `run ... --resume` | Continues a run stopped by a rate limit |
| `report DIR` | Rebuilds `summary.json` and `report.md` |
| `compare BEFORE AFTER` | Before/after table, blocked answers, false blocks |
| `calibrate LABELS` | Judge-versus-human agreement on hand-labelled claims |

Other `run` options: `--limit`, `--judge-model`, `--max-rps`, `--app-delay` (pause between
questions, for per-minute token limits), `--no-judge`, `--no-number-check`. Every run folder holds `config.json` (dataset hash, models, threshold,
git commit, timestamp), so each number can be traced to its inputs.

## Write your own adapter

An adapter is one function from a question to an `AppResponse`. Contexts go in rank order.

```python
from groundcheck import AppResponse, Context
from my_app import retriever, generate  # your code


def run(question: str) -> AppResponse:
    chunks = retriever.search(question, k=5)
    return AppResponse(
        answer=generate(question, chunks),
        contexts=[Context(id=c.id, text=c.text, source=c.filename) for c in chunks],
    )
```

Save it as `adapters/my_adapter.py` and pass `--adapter adapters.my_adapter:run`.

If your app's dependencies clash with GroundCheck's, run it in its own virtualenv with
`adapters/_bridge.py`, as the two bundled adapters do: a worker process imports the app and
exchanges one JSON line per question. GroundCheck's core never imports LangGraph, Chroma or
any app code.

## Metrics

| Metric | Definition |
|---|---|
| **Retrieval hit@5** | Answerable items with `expected_sources` or `evidence`. A hit means one of the first 5 contexts comes from an expected source **or** contains an evidence string (case and whitespace ignored). No retrieval counts as a miss and is also reported as the *no-retrieval rate*. *Evidence-only hit@5* is the stricter variant. |
| **Faithfulness** | Answerable items. The judge splits the answer into atomic claims, then labels each `supported` or `unsupported` using only the retrieved contexts. Score = supported / total. Answers with no factual claims are `n/a`, not 100%. |
| **Hallucination rate** | Unanswerable items. Substantive answers / items. A conservative regex recognises unmistakable refusals; everything else goes to the judge. Lower is better. |
| **Numeric-claim consistency** | Every number in an answer must match a ground-truth fact (within `tolerance_pct`) or a number in the context (within 1%). Fully deterministic. *Ground-truth numbers stated* separately counts how many expected values the answer actually gave. |

Notes on the choices:

- **Finance hit@5.** The context is the generated SQL plus its rows; `evidence` is the expected
  ticker or date. It shows the query targeted the right thing, not that the value is right
  (the numeric metrics cover that).
- **Numbers.** Handles `₹`/`Rs`/`INR`, Indian and Western commas, `%` (also matched against
  fractions such as `0.052`), crore, lakh, thousand, million and billion. Dates, years, labels
  such as "14-day", list numbering and numbers repeated from the question are not claims.
  Finance numbers are checked against result values only, never against literals in the SQL.
- **Several retrievals.** If the mythology agent calls its retriever more than once, contexts
  are kept in call order, so hit@5 looks at the first call's results.

## Grounding guardrail

```python
guarded = with_guardrail(adapter_fn, judge, threshold=0.8, check_numbers=True)
```

An answer is replaced with *"I couldn't find enough support in the sources to answer this
reliably."* when:

1. it makes factual claims and nothing was retrieved, or
2. fewer than `threshold` of its claims are supported (same code as the faithfulness metric), or
3. it states a number that is not in the context, or
4. the judge fails to return a valid verdict (the guardrail fails closed).

`meta["guardrail"]` keeps the reason and the original answer. The trade-off is that strictness
also blocks some correct answers; `compare` lists these **false blocks** by checking each
blocked answer against the reference answer. A baseline/guarded pair made with `--replay`
judges identical app answers, so the difference is the guardrail's alone.

## Evaluating the two apps

| App | Retrieved context | Dataset |
|---|---|---|
| [Greek Mythology RAG](https://github.com/Dupinderr/Greek-Mythology-Chatbot) (LangGraph, `openai/gpt-oss-20b`, Chroma) | top-5 text chunks | 25 items, 7 unanswerable |
| Financial Insight Copilot, v1 text-to-SQL path (SQLite; model: see below) | generated SQL + result rows | 20 items, 6 unanswerable |

Set `MYTHOLOGY_APP_PATH` and `FINANCE_APP_PATH` in `.env`. Each app needs its own virtualenv
and its own `.env`.

**Model availability.** The finance app hard-codes `llama-3.3-70b-versatile`, which Groq no
longer serves. Either update the app or set `FINANCE_MODEL` in `.env`; the model that answered
is recorded in every result (`meta.model`).

**Judge model.** The default is `qwen/qwen3.8-27b`, a different model family from the
`gpt-oss` model the mythology app uses. Change it with `--judge-model`.

The datasets are `datasets/*.draft.jsonl` until a human has verified every answer. After
review:

```bash
cp datasets/mythology.draft.jsonl datasets/mythology.jsonl
```

```bash
groundcheck run --dataset datasets/mythology.jsonl --adapter adapters.mythology_adapter:run --out reports/mythology_baseline --max-rps 0.2
```

```bash
groundcheck run --dataset datasets/mythology.jsonl --replay reports/mythology_baseline --guardrail --out reports/mythology_guarded --max-rps 0.2
```

```bash
groundcheck compare reports/mythology_baseline reports/mythology_guarded
```

Repeat with `finance` in place of `mythology`. Finance numeric facts are filled from the
database, never by a model:

```bash
python scripts/fill_numeric_facts.py datasets/finance.draft.jsonl
```

## Results

All numbers below come from runs committed under `reports/` on the human-verified datasets
(17 Dec 2026). Judge: `qwen/qwen3.8-27b`.

### Judge–human agreement

The judge agreed with my hand labels on **14 of 15 claims (93.3%)**: 0 too lenient, 1 too
strict (`reports/calibration.json`).

### Mythology app (`openai/gpt-oss-20b`)

| Metric | Baseline | n |
|---|---|---|
| Retrieval hit@5 | 100.0% | 18 |
| Evidence-only hit@5 | 72.2% | 18 |
| Faithfulness (mean) | 76.5% | 18 |
| Fully faithful answers | 27.8% | 18 |
| Hallucination rate (unanswerable) | 0.0% | 7 |

The app declined all 7 unanswerable questions. Its weakness is the opposite one: it states the
right fact, then adds background the retrieved passages do not contain ("Hera appointed
*Argus Panoptes*", "Pegasus was later tamed by Minerva").

### Guardrail threshold

Baseline answers replayed through the guardrail, so only the threshold changes. Correctness is
judged only for blocked answers (against the reference), so "wrong answers caught" cannot be
compared with a total of wrong answers.

| Threshold | Blocked | Wrong answers caught | Correct answers blocked | Report |
|---|---|---|---|---|
| 0.8 (default) | 9 | 2 | 7 | `reports/mythology_guarded` |
| 0.6 | 3 | 1 | 2 | `reports/mythology_guarded_t06` |
| 0.4 | 1 | 1 | 0 | `reports/mythology_guarded_t04` |

At the default 0.8 the guardrail does more harm than good on this app: most blocked answers
were correct but padded with unsupported detail. At 0.4 it blocked only one answer, a real
error. Asked what follows from the six pomegranate seeds, the app said Proserpina must stay
with Pluto "for the rest of the year"; the book says one month for each seed.

0.4 was chosen by looking at these same 18 answers, so this table alone does not show it
generalises. It is fixed in advance and applied unchanged to the finance app below.

### Finance app (`openai/gpt-oss-120b`)

| Metric | Baseline | Guarded (0.4) | n |
|---|---|---|---|
| Retrieval hit@5 | 100.0% | 100.0% | 14 |
| Faithfulness (mean) | 100.0% | 100.0% | 11 |
| Hallucination rate (unanswerable) | 0.0% | 0.0% | 6 |
| Numeric-claim consistency | 100.0% | 100.0% | 13 |
| Ground-truth numbers stated | 76.9% | 76.9% | 13 |
| Answers blocked / false blocks | 0 / 0 | 0 / 0 | |

Reports: `reports/finance_baseline`, `reports/finance_guarded_t04`.

The guardrail at 0.4, fixed before this run, blocked nothing and so blocked no correct answer.
It also had nothing to catch: every answer was grounded in its SQL result. The app's three
misses were grounded in the *wrong* result, which the guardrail cannot see (see Limitations):

- **Date lookups return no rows** (fin-001, fin-002). Dates are stored as
  `2025-03-28 00:00:00.000000`, and the generated SQL compares with `Date = '2025-03-28'`.
- **NULLs sort first** (fin-012). The first row has no daily return, and SQLite puts NULL
  first in `ORDER BY daily_return ASC`, so "worst return" came back as `None`.

Both are bugs in the app's SQL generation, found only by checking answers against known values.

**After fixing them** (app commit `2afd724`: dates stored as `YYYY-MM-DD`, and the schema
prompt tells the model to filter NULLs when ordering), a fresh run (`reports/finance_fixed`)
stated the expected value on **13 of 13** numeric questions, up from 10, with faithfulness
100% (14) and hallucination 0/6. Numeric-claim consistency fell to 94.1% (16/17) because of
one truncated answer: on an unanswerable question it declined correctly but was cut off at
"…on 202", and the stray "202" counts as an unsupported number. This is a fresh run, not a
replay, so other small differences are run-to-run variation.

### Reproducing the calibration

To measure agreement, label the claims yourself, then run the calibration:

```bash
python scripts/label_claims.py datasets/judge_labels.draft.jsonl datasets/judge_labels.jsonl
```

```bash
groundcheck calibrate datasets/judge_labels.jsonl
```

## Limitations

- **Small dataset** (45 items): one item moves a rate by several points.
- **LLM-judge bias.** There is a single judge model, and models can favour answers from their
  own family. The default judge differs in family from `gpt-oss`; if you judge a `gpt-oss` app
  with a `gpt-oss` judge, say so next to the numbers.
- **hit@5 is string matching.** A source-name match is lenient: any chunk of the right book
  counts. Compare it with evidence-only hit@5.
- **Numeric checks are approximate.** Numbers written as words ("nine heads") are ignored.
  With many result rows a wrong value can fall within 1% of some other row. Values the app
  derives itself (differences, growth rates) are not in the rows, so they are flagged. A bare
  integer between 1900 and 2100 is read as a year.
- **Empty answers** count as declining on unanswerable questions; reports list how many there
  were, so a silent app does not pass unnoticed.
- **Threshold picked on test data.** The 0.4 threshold was chosen on the mythology answers;
  the finance run was not tuned on, but it held no ungrounded answers, so it shows only that
  0.4 did not block correct answers there, not that it catches errors in general.
- **The guardrail only checks grounding.** An answer faithfully built on the wrong passage or
  the wrong SQL query passes.
- **Cost.** The guardrail adds judge calls and latency. Groq's free tier has daily token
  limits, so a full evaluation may span more than a day (`--resume`; verdicts are cached).
- **App answers vary.** Even at temperature 0, two separate runs can differ; use `--replay`
  for a paired comparison.

## Development

```bash
ruff check . && ruff format --check . && pytest
```

Tests use fakes and need no network or key. `.github/workflows/ci.yml` runs them on every push;
`eval.yml` is a manual run against the pretend app using the `GROQ_API_KEY` repository secret.
A file-by-file explanation is in [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md).
