"""Fill numeric_facts[].value by running each fact's SQL against the finance database.

Ground truth only ever comes from the database, never from a language model.

    python scripts/fill_numeric_facts.py datasets/finance.draft.jsonl
"""

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

from dotenv import find_dotenv, load_dotenv


def scalar(db: sqlite3.Connection, sql: str) -> float:
    rows = db.execute(sql).fetchmany(2)
    if len(rows) != 1 or len(rows[0]) != 1:
        raise ValueError("the query must return exactly one row with one column")
    if not isinstance(rows[0][0], int | float):
        raise ValueError(f"the query returned a non-number: {rows[0][0]!r}")
    return float(rows[0][0])


def fill(dataset: Path, database: Path) -> tuple[list[str], list[str]]:
    """Return the new file lines and any problems."""
    lines, problems = [], []
    db = sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)
    try:
        for line in dataset.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            for fact in item.get("numeric_facts", []):
                if not fact.get("sql"):
                    continue
                try:
                    value = scalar(db, fact["sql"])
                except (sqlite3.Error, ValueError) as e:
                    problems.append(f"{item['id']} '{fact['name']}': {e}")
                    continue
                if fact.get("value") != value:
                    print(f"{item['id']}  {fact['name']}: {fact.get('value')} -> {value}")
                fact["value"] = value
            lines.append(json.dumps(item, ensure_ascii=False))
    finally:
        db.close()
    return lines, problems


def main() -> None:
    load_dotenv(find_dotenv(usecwd=True))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--db", type=Path, help="default: $FINANCE_APP_PATH/financial_data.db")
    args = parser.parse_args()
    database = args.db
    if database is None:
        if not os.getenv("FINANCE_APP_PATH"):
            sys.exit("set FINANCE_APP_PATH in .env or pass --db")
        database = Path(os.environ["FINANCE_APP_PATH"]) / "financial_data.db"
    if not database.exists():
        sys.exit(f"database not found: {database}")
    lines, problems = fill(args.dataset, database)
    args.dataset.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if problems:
        sys.exit("\n".join(problems))
    print("done")


if __name__ == "__main__":
    main()
