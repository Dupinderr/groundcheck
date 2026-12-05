import json
import shutil
from pathlib import Path

from typer.testing import CliRunner

from groundcheck.cli import app

FIXTURE = Path(__file__).resolve().parents[1] / "datasets" / "fixture.jsonl"
cli = CliRunner()


def test_smoke_validate_run_report_compare(tmp_path):
    dataset = tmp_path / "three.jsonl"
    dataset.write_text("\n".join(FIXTURE.read_text().splitlines()[:3]) + "\n")
    assert cli.invoke(app, ["validate", str(dataset)]).exit_code == 0

    out = tmp_path / "run"
    args = ["run", "--dataset", str(dataset), "--adapter", "adapters.fake_adapter:run"]
    result = cli.invoke(app, [*args, "--out", str(out), "--no-judge"])
    assert result.exit_code == 0, result.output
    for name in ("results.jsonl", "summary.json", "report.md", "config.json"):
        assert (out / name).exists()
    assert json.loads((out / "summary.json").read_text())["n_items"] == 3
    assert cli.invoke(app, ["report", str(out)]).exit_code == 0

    second = tmp_path / "run2"
    cli.invoke(app, [*args, "--out", str(second), "--no-judge"])
    assert cli.invoke(app, ["compare", str(out), str(second)]).exit_code == 0
    assert (second / "compare.md").exists()


def test_refuses_to_overwrite_a_run(tmp_path):
    shutil.copy(FIXTURE, tmp_path / "d.jsonl")
    args = [
        "run",
        "--dataset",
        str(tmp_path / "d.jsonl"),
        "--no-judge",
        "--out",
        str(tmp_path / "r"),
    ]
    args += ["--adapter", "adapters.fake_adapter:run", "--limit", "1"]
    assert cli.invoke(app, args).exit_code == 0
    assert cli.invoke(app, args).exit_code == 1


def test_invalid_dataset_fails(tmp_path):
    bad = tmp_path / "bad.jsonl"
    bad.write_text("{}\n")
    result = cli.invoke(app, ["validate", str(bad)])
    assert result.exit_code == 1 and "invalid" in result.output


def test_guardrail_needs_judge(tmp_path):
    args = ["run", "--dataset", str(FIXTURE), "--out", str(tmp_path), "--no-judge", "--guardrail"]
    args += ["--adapter", "adapters.fake_adapter:run"]
    assert cli.invoke(app, args).exit_code == 1
