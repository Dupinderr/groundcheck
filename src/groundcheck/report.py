"""Turn per-item results into summary.json, report.md and before/after comparisons."""

import json
from pathlib import Path

from groundcheck.models import ItemResult, RunSummary
from groundcheck.runner import load_results

# (label, summary field, denominator field, kind)
HEADLINE = [
    ("Retrieval hit@5", "hit_at_5", "retrieval_n", "pct"),
    ("Evidence-only hit@5", "evidence_hit_at_5", None, "pct"),
    ("No-retrieval rate", "no_retrieval_rate", "retrieval_n", "pct"),
    ("Faithfulness (mean)", "faithfulness_mean", "faithfulness_n", "pct"),
    ("Fully faithful answers", "fully_faithful_rate", "faithfulness_n", "pct"),
    ("Hallucination rate (unanswerable)", "hallucination_rate", "hallucination_n", "pct"),
    ("Numeric-claim consistency", "numeric_consistency", "numbers_n", "pct"),
    ("Ground-truth numbers stated", "facts_stated_rate", "facts_n", "pct"),
    ("Answers blocked", "blocked", None, "int"),
    ("Correct answers blocked (false blocks)", "false_blocks", "blocked_answerable", "int"),
    ("Mean latency (ms)", "avg_latency_ms", None, "int"),
    ("Judge tokens", "judge_tokens", None, "int"),
]


def _ratio(part: float, whole: int) -> float | None:
    return part / whole if whole else None


def summarize(results: list[ItemResult]) -> RunSummary:
    ok = [r for r in results if not r.app_error]
    retrieval = [r.retrieval for r in ok if r.retrieval]
    with_evidence = [x for x in retrieval if x.evidence_hit is not None]
    faith = [r.faithfulness for r in ok if r.faithfulness]
    scored = [f for f in faith if f.status == "scored"]
    refusals = [r.hallucination for r in ok if r.hallucination]
    refusals_scored = [h for h in refusals if h.status == "scored"]
    numbers = [n for r in ok if r.numeric for n in r.numeric.numbers]
    facts = sum(r.numeric.facts_total for r in ok if r.numeric)
    stated = sum(r.numeric.facts_stated for r in ok if r.numeric)
    blocked = [r for r in ok if r.blocked]
    latencies = [r.latency_ms for r in ok if r.latency_ms is not None]
    judge_errors = (
        sum(f.status == "judge_error" for f in faith)
        + sum(h.status == "judge_error" for h in refusals)
        + sum(bool(r.block_check and r.block_check.status == "judge_error") for r in ok)
        + sum(r.meta.get("guardrail", {}).get("reason") == "judge_error" for r in ok)
    )
    return RunSummary(
        n_items=len(results),
        n_answerable=sum(r.answerable for r in results),
        n_unanswerable=sum(not r.answerable for r in results),
        app_errors=len(results) - len(ok),
        empty_answers=sum(not r.answer.strip() for r in ok),
        judge_errors=judge_errors,
        hit_at_5=_ratio(sum(x.hit for x in retrieval), len(retrieval)),
        evidence_hit_at_5=_ratio(sum(x.evidence_hit for x in with_evidence), len(with_evidence)),
        no_retrieval_rate=_ratio(sum(x.no_retrieval for x in retrieval), len(retrieval)),
        retrieval_n=len(retrieval),
        faithfulness_mean=_ratio(sum(f.score for f in scored), len(scored)),
        fully_faithful_rate=_ratio(sum(f.score == 1.0 for f in scored), len(scored)),
        faithfulness_n=len(scored),
        faithfulness_na=sum(f.status == "n/a" for f in faith),
        hallucination_rate=_ratio(
            sum(not h.refused for h in refusals_scored), len(refusals_scored)
        ),
        hallucination_n=len(refusals_scored),
        numeric_consistency=_ratio(sum(n.consistent for n in numbers), len(numbers)),
        numbers_n=len(numbers),
        facts_stated_rate=_ratio(stated, facts),
        facts_n=facts,
        blocked=len(blocked),
        blocked_answerable=sum(r.answerable for r in blocked),
        blocked_unanswerable=sum(not r.answerable for r in blocked),
        false_blocks=sum(bool(r.block_check and r.block_check.original_correct) for r in blocked),
        avg_latency_ms=_ratio(sum(latencies), len(latencies)),
        judge_tokens=sum(r.judge_tokens for r in results),
    )


def format_value(value, kind: str) -> str:
    if value is None:
        return "n/a"
    return f"{100 * value:.1f}%" if kind == "pct" else f"{value:.0f}"


def headline_rows(summary: RunSummary) -> list[tuple[str, str, str]]:
    return [
        (
            label,
            format_value(getattr(summary, field), kind),
            str(getattr(summary, n_field)) if n_field else "",
        )
        for label, field, n_field, kind in HEADLINE
    ]


def _table(header: list[str], rows: list) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |" for row in rows]
    return "\n".join(lines)


def _short(text: str, limit: int = 300) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def problems(result: ItemResult) -> tuple[float, list[str]]:
    """How bad an item is, with the reasons."""
    score, reasons = 0.0, []
    if result.app_error:
        return 5.0, [f"app error: {result.app_error}"]
    if not result.answer.strip():
        score += 2
        reasons.append("the app returned an empty answer")
    if result.hallucination and result.hallucination.refused is False:
        score += 3
        reasons.append(f"answered an unanswerable question: {result.hallucination.reason}")
    faith = result.faithfulness
    if faith and faith.status == "scored" and faith.score < 1:
        score += 3 * (1 - faith.score)
        reasons += [
            f"unsupported claim: {c.claim} ({c.reason})"
            for c in faith.claims
            if c.label == "unsupported"
        ]
    if result.numeric:
        bad = [n.raw for n in result.numeric.numbers if not n.consistent]
        if bad:
            score += len(bad)
            reasons.append("inconsistent numbers: " + ", ".join(bad))
        if result.numeric.missing_facts:
            score += 0.5
            reasons.append("ground truth not stated: " + ", ".join(result.numeric.missing_facts))
    if result.retrieval and not result.retrieval.hit:
        score += 0.5
        reasons.append(
            "no retrieval" if result.retrieval.no_retrieval else "retrieval miss in top 5"
        )
    return score, reasons


def _tag_rows(results: list[ItemResult]) -> list[list]:
    rows = []
    for tag in sorted({t for r in results for t in r.tags}):
        s = summarize([r for r in results if tag in r.tags])
        rows.append(
            [
                tag,
                s.n_items,
                format_value(s.hit_at_5, "pct"),
                format_value(s.faithfulness_mean, "pct"),
                format_value(s.hallucination_rate, "pct"),
                format_value(s.numeric_consistency, "pct"),
            ]
        )
    return rows


def render_report(results: list[ItemResult], config: dict) -> str:
    s = summarize(results)
    out = [f"# GroundCheck report: {config.get('dataset', 'unknown dataset')}", ""]
    if config.get("draft_dataset"):
        out += ["> **Draft dataset.** Answers not yet human-verified; do not publish.", ""]
    if config.get("complete") is False:
        out += ["> **Incomplete run.** Re-run with `--resume` to finish.", ""]
    settings = [
        "adapter",
        "judge_model",
        "guardrail",
        "replayed_from",
        "dataset_hash",
        "git_commit",
        "git_dirty",
        "timestamp",
    ]
    out += [_table(["Setting", "Value"], [[k, config.get(k)] for k in settings]), ""]
    out += [
        f"Items: {s.n_items} ({s.n_answerable} answerable, {s.n_unanswerable} unanswerable). "
        f"App errors: {s.app_errors}. Judge errors: {s.judge_errors}. "
        f"Empty answers: {s.empty_answers}. "
        f"Answers with no factual claims (faithfulness n/a): {s.faithfulness_na}.",
        "",
        "## Headline metrics",
        "",
        _table(["Metric", "Value", "n"], headline_rows(s)),
        "",
    ]
    tags = _tag_rows(results)
    if tags:
        header = ["Tag", "Items", "hit@5", "Faithfulness", "Hallucination", "Numeric"]
        out += ["## Per tag", "", _table(header, tags), ""]

    ranked = sorted(((problems(r), r) for r in results), key=lambda x: -x[0][0])
    out += ["## Worst items", ""]
    worst = [(reasons, r) for (score, reasons), r in ranked if score > 0][:5]
    if not worst:
        out += ["No problems found.", ""]
    for reasons, r in worst:
        out += [f"### {r.id}", "", f"**Q:** {r.question}", "", f"**A:** {_short(r.answer)}", ""]
        out += [f"- {_short(reason)}" for reason in reasons] + [""]

    inconsistent = [
        [r.id, n.raw, n.value]
        for r in results
        if r.numeric
        for n in r.numeric.numbers
        if not n.consistent
    ]
    if inconsistent:
        header = ["Item", "As written", "Value"]
        out += ["## Inconsistent numbers", "", _table(header, inconsistent), ""]

    columns = [
        [r.id, "yes" if r.blocked else "", format_value(r.latency_ms, "int"), r.judge_tokens]
        for r in results
    ]
    header = ["Item", "Blocked", "Latency (ms)", "Judge tokens"]
    out += ["## Per item", "", _table(header, columns), ""]
    return "\n".join(out)


def read_config(run_dir: Path) -> dict:
    path = Path(run_dir) / "config.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def write_report(run_dir: Path) -> RunSummary:
    run_dir = Path(run_dir)
    results = load_results(run_dir)
    summary = summarize(results)
    (run_dir / "summary.json").write_text(summary.model_dump_json(indent=2) + "\n", "utf-8")
    (run_dir / "report.md").write_text(render_report(results, read_config(run_dir)), "utf-8")
    return summary


def compare_rows(before: RunSummary, after: RunSummary) -> list[list[str]]:
    rows = []
    for label, field, n_field, kind in HEADLINE:
        a, b = getattr(before, field), getattr(after, field)
        if a is None or b is None:
            delta = "n/a"
        elif kind == "pct":
            delta = f"{100 * (b - a):+.1f} pts"
        else:
            delta = f"{b - a:+.0f}"
        n = f"{getattr(before, n_field)} / {getattr(after, n_field)}" if n_field else ""
        rows.append([label, format_value(a, kind), format_value(b, kind), delta, n])
    return rows


def compare_runs(before_dir: Path, after_dir: Path) -> tuple[list[list[str]], str]:
    before, after = load_results(before_dir), load_results(after_dir)
    config_a, config_b = read_config(before_dir), read_config(after_dir)
    common = {r.id for r in before if not r.app_error} & {r.id for r in after if not r.app_error}
    if not common:
        raise ValueError("the two runs have no successfully answered items in common")
    excluded = len({r.id for r in before} | {r.id for r in after}) - len(common)
    before = [r for r in before if r.id in common]
    after = [r for r in after if r.id in common]
    rows = compare_rows(summarize(before), summarize(after))

    out = [f"# Before / after: {Path(before_dir).name} vs {Path(after_dir).name}", ""]
    if config_a.get("dataset_hash") != config_b.get("dataset_hash"):
        out += ["> **Warning:** the runs used different dataset versions.", ""]
    if config_b.get("draft_dataset") or config_a.get("draft_dataset"):
        out += ["> **Draft dataset.** Answers not yet human-verified; do not publish.", ""]
    paired = bool(config_b.get("replayed_from"))
    out += [
        f"Compared on {len(common)} items answered in both runs ({excluded} excluded). "
        + (
            "The after run replayed the before run's app answers."
            if paired
            else "The app was called separately in each run, so answers may differ by chance."
        ),
        "",
        _table(["Metric", "Before", "After", "Delta", "n (before / after)"], rows),
        "",
        "Faithfulness after the guardrail covers only delivered answers: a blocked answer "
        "makes no claims, so check the n column.",
        "",
        "## Blocked answers",
        "",
    ]
    blocked = [r for r in after if r.blocked]
    if not blocked:
        out += ["Nothing was blocked.", ""]
    for r in blocked:
        info = r.meta["guardrail"]
        if not r.answerable:
            verdict = "unanswerable question"
        elif r.block_check is None or r.block_check.status != "scored":
            verdict = "correctness unknown"
        elif r.block_check.original_correct:
            verdict = "**FALSE BLOCK** (the answer matched the reference)"
        else:
            verdict = "answer did not match the reference"
        out += [
            f"### {r.id}: {info['reason']}, {verdict}",
            "",
            f"**Q:** {r.question}",
            "",
            f"**Blocked answer:** {_short(info.get('original_answer', ''), 600)}",
            "",
        ]
        out += [f"- unsupported claim: {_short(c)}" for c in info.get("unsupported_claims", [])]
        if info.get("unsupported_numbers"):
            out += ["- unsupported numbers: " + ", ".join(info["unsupported_numbers"])]
        out += [""]

    false_blocks = [r.id for r in blocked if r.block_check and r.block_check.original_correct]
    missed = [r.id for r in after if r.hallucination and r.hallucination.refused is False]
    out += [
        "## Summary of the trade-off",
        "",
        f"- Blocked: {len(blocked)}",
        f"- False blocks: {', '.join(false_blocks) or 'none'}",
        f"- Unanswerable questions still answered: {', '.join(missed) or 'none'}",
        "",
    ]
    return rows, "\n".join(out)
