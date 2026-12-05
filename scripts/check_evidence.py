"""Check that every evidence string in a mythology dataset really occurs in its source books.

python scripts/check_evidence.py datasets/mythology.draft.jsonl
"""

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import find_dotenv, load_dotenv


def normalise(text: str) -> str:
    return " ".join(text.lower().split())


def main() -> None:
    load_dotenv(find_dotenv(usecwd=True))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--sources", type=Path, help="default: $MYTHOLOGY_APP_PATH/sources")
    args = parser.parse_args()
    folder = args.sources or Path(os.getenv("MYTHOLOGY_APP_PATH", "")) / "sources"
    books = {p.name: normalise(p.read_text(encoding="utf-8")) for p in folder.glob("*.txt")}
    if not books:
        sys.exit(f"no .txt sources in {folder}")
    problems = []
    for line in args.dataset.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        expected = item.get("expected_sources", [])
        problems += [f"{item['id']}: unknown source {s}" for s in expected if s not in books]
        searched = [books[s] for s in expected if s in books] or list(books.values())
        for evidence in item.get("evidence", []):
            if not any(normalise(evidence) in book for book in searched):
                problems.append(f"{item['id']}: evidence not found: {evidence!r}")
    if problems:
        sys.exit("\n".join(problems))
    print("all sources and evidence strings found")


if __name__ == "__main__":
    main()
