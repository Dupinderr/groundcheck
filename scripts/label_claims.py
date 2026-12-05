"""Hand-label judge claims one at a time. Progress is saved after every answer.

python scripts/label_claims.py datasets/judge_labels.draft.jsonl datasets/judge_labels.jsonl
"""

import argparse
import json
from pathlib import Path

KEYS = {"s": "supported", "u": "unsupported"}


def label(source: Path, target: Path, ask=input) -> int:
    """Return how many claims are still unlabelled."""
    path = target if target.exists() else source
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    for number, row in enumerate(rows, 1):
        if row.get("label") in KEYS.values():
            continue
        print(f"\n--- {number}/{len(rows)}\n\nCONTEXT:\n{row['context']}\n\nCLAIM: {row['claim']}")
        answer = ""
        while answer not in (*KEYS, "q"):
            answer = ask("[s]upported  [u]nsupported  [q]uit > ").strip().lower()
        if answer == "q":
            break
        row["label"] = KEYS[answer]
        text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        target.write_text(text, encoding="utf-8")
    return sum(r.get("label") not in KEYS.values() for r in rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    print(f"\n{label(args.source, args.target)} claims left to label")


if __name__ == "__main__":
    main()
