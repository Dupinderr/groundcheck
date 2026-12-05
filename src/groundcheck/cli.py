"""Command line interface: validate, run, report, compare, calibrate."""

import json
from pathlib import Path
from typing import Annotated

import typer
from dotenv import find_dotenv, load_dotenv
from rich.console import Console
from rich.table import Table

from groundcheck.adapter import load_adapter
from groundcheck.dataset import DatasetError, file_hash, load_dataset, read_jsonl
from groundcheck.guardrail import DEFAULT_THRESHOLD
from groundcheck.judge import (
    DEFAULT_MODEL,
    GroqJudge,
    JudgeCalibration,
    JudgeUnavailable,
    calibrate,
)
from groundcheck.report import compare_runs, headline_rows, write_report
from groundcheck.runner import replay_adapter, run_dataset

app = typer.Typer(no_args_is_help=True, add_completion=False, help=__doc__)
console = Console()

JudgeModel = Annotated[str, typer.Option(help="Groq model used as the judge.")]
MaxRps = Annotated[float | None, typer.Option(help="Maximum judge requests per second.")]


@app.callback()
def _setup():
    load_dotenv(find_dotenv(usecwd=True))


def _fail(message: str):
    console.print(message, style="red", markup=False)
    raise typer.Exit(1)


def _load(path: Path, allow_unfilled: bool = False):
    if not path.exists():
        _fail(f"{path} does not exist")
    try:
        return load_dataset(path, allow_unfilled)
    except DatasetError as e:
        _fail(f"{path} is invalid:\n{e}")


def _print_table(title: str, header: list[str], rows: list):
    table = Table(title=title)
    for column in header:
        table.add_column(column)
    for row in rows:
        table.add_row(*[str(c) for c in row])
    console.print(table)


@app.command()
def validate(
    dataset: Path,
    allow_unfilled: Annotated[
        bool, typer.Option(help="Accept numeric facts whose value is not filled in yet.")
    ] = False,
):
    """Check a dataset's schema, ids and answerability rules."""
    items = _load(dataset, allow_unfilled)
    answerable = sum(i.answerable for i in items)
    console.print(
        f"OK: {len(items)} items ({answerable} answerable, {len(items) - answerable} unanswerable)",
        markup=False,
    )


@app.command()
def run(
    dataset: Annotated[Path, typer.Option(help="Golden dataset (JSONL).")],
    out: Annotated[Path, typer.Option(help="Output folder for this run.")],
    adapter: Annotated[str | None, typer.Option(help="'module:function' to evaluate.")] = None,
    replay: Annotated[
        Path | None, typer.Option(help="Reuse app answers from this run instead of an adapter.")
    ] = None,
    guardrail: Annotated[bool, typer.Option(help="Apply the grounding guardrail.")] = False,
    threshold: Annotated[float, typer.Option(min=0, max=1)] = DEFAULT_THRESHOLD,
    number_check: Annotated[
        bool, typer.Option(help="Guardrail also blocks numbers absent from the context.")
    ] = True,
    judge: Annotated[bool, typer.Option(help="--no-judge runs only deterministic metrics.")] = True,
    limit: Annotated[int | None, typer.Option(min=1)] = None,
    resume: Annotated[bool, typer.Option(help="Keep finished items from an earlier run.")] = False,
    judge_model: JudgeModel = DEFAULT_MODEL,
    max_rps: MaxRps = None,
    app_delay: Annotated[
        float, typer.Option(min=0, help="Seconds to wait between questions to the app.")
    ] = 0.0,
):
    """Run a dataset through an app and score it."""
    if (adapter is None) == (replay is None):
        _fail("give exactly one of --adapter or --replay")
    if guardrail and not judge:
        _fail("the guardrail needs the judge")
    if (out / "results.jsonl").exists() and not resume:
        _fail(f"{out} already has results; use --resume or another --out")
    items = _load(dataset)[:limit]
    try:
        if replay:
            get_response = replay_adapter(replay)
        else:
            function = load_adapter(adapter)

            def get_response(item):
                return function(item.question)

    except (ImportError, ValueError, FileNotFoundError) as e:
        _fail(str(e))

    the_judge = GroqJudge(model=judge_model, max_rps=max_rps) if judge else None
    guard = {"threshold": threshold, "check_numbers": number_check} if guardrail else None
    config = {
        "dataset": dataset.name,
        "dataset_hash": file_hash(dataset),
        "draft_dataset": ".draft" in dataset.name,
        "adapter": adapter,
        "replayed_from": replay.name if replay else None,
        "judge_model": judge_model if judge else None,
        "guardrail": guard,
        "limit": limit,
    }

    def progress(result):
        status = "app error" if result.app_error else "blocked" if result.blocked else "ok"
        console.print(f"  {result.id}: {status}", markup=False)

    try:
        run_dataset(items, get_response, out, config, the_judge, guard, resume, progress, app_delay)
    except JudgeUnavailable as e:
        write_report(out)
        _fail(f"stopped: {e}\nFinished items are saved. Re-run the same command with --resume.")
    except ValueError as e:
        _fail(str(e))
    summary = write_report(out)
    _print_table(out.name, ["Metric", "Value", "n"], headline_rows(summary))
    if summary.app_errors:
        console.print(f"{summary.app_errors} item(s) hit app errors; see report.md", markup=False)


@app.command()
def report(run_dir: Path):
    """Rebuild summary.json and report.md for a run, and print the headline table."""
    try:
        summary = write_report(run_dir)
    except FileNotFoundError as e:
        _fail(str(e))
    _print_table(run_dir.name, ["Metric", "Value", "n"], headline_rows(summary))
    console.print(f"wrote {run_dir / 'report.md'}", markup=False)


@app.command()
def compare(
    before: Path,
    after: Path,
    out: Annotated[Path | None, typer.Option(help="Default: <after>/compare.md")] = None,
):
    """Before/after table for two runs."""
    try:
        rows, markdown = compare_runs(before, after)
    except (FileNotFoundError, ValueError) as e:
        _fail(str(e))
    out = out or after / "compare.md"
    out.write_text(markdown, encoding="utf-8")
    _print_table("before / after", ["Metric", "Before", "After", "Delta", "n"], rows)
    console.print(f"wrote {out}", markup=False)


@app.command("calibrate")
def calibrate_command(
    labels: Path,
    out: Annotated[Path, typer.Option()] = Path("reports/calibration.json"),
    judge_model: JudgeModel = DEFAULT_MODEL,
    max_rps: MaxRps = None,
):
    """Measure how often the judge agrees with your hand labels."""
    try:
        rows = [row for _, row in read_jsonl(labels)]
        result = calibrate(rows, GroqJudge(model=judge_model, max_rps=max_rps))
    except (FileNotFoundError, DatasetError, JudgeCalibration, JudgeUnavailable) as e:
        _fail(str(e))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    console.print(
        f"Judge-human agreement: {result['agreement_pct']}% ({result['agreed']}/{result['n']}); "
        f"too lenient {result['judge_too_lenient']}, too strict {result['judge_too_strict']}",
        markup=False,
    )
    console.print(f"wrote {out}", markup=False)


if __name__ == "__main__":
    app()
