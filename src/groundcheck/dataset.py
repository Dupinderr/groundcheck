"""Load and validate golden datasets (JSONL)."""

import hashlib
import json
from pathlib import Path

from pydantic import ValidationError

from groundcheck.models import GoldenItem


class DatasetError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


def read_jsonl(path: Path) -> list[tuple[int, dict]]:
    rows, problems = [], []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append(f"line {number}: invalid JSON ({e.msg})")
            continue
        if not isinstance(row, dict):
            problems.append(f"line {number}: expected a JSON object")
            continue
        rows.append((number, row))
    if problems:
        raise DatasetError(problems)
    return rows


def load_dataset(path: Path, allow_unfilled: bool = False) -> list[GoldenItem]:
    """Return all items, or raise DatasetError listing every problem at once."""
    items, problems, seen = [], [], {}
    for number, row in read_jsonl(path):
        try:
            item = GoldenItem.model_validate(row)
        except ValidationError as e:
            details = "; ".join(
                f"{'.'.join(map(str, err['loc'])) or 'item'}: {err['msg']}" for err in e.errors()
            )
            problems.append(f"line {number}: {details}")
            continue
        if item.id in seen:
            problems.append(
                f"line {number}: duplicate id '{item.id}' (first on line {seen[item.id]})"
            )
        seen[item.id] = number
        if not allow_unfilled:
            for fact in item.numeric_facts:
                if fact.value is None:
                    problems.append(f"line {number}: numeric fact '{fact.name}' has no value")
        items.append(item)
    if not items and not problems:
        problems.append("dataset is empty")
    if problems:
        raise DatasetError(problems)
    return items


def file_hash(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
