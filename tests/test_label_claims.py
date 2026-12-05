import json

from scripts.label_claims import label


def test_labels_are_saved_and_resumable(tmp_path):
    source, target = tmp_path / "draft.jsonl", tmp_path / "labels.jsonl"
    rows = [{"id": i, "claim": "c", "context": "x", "label": None} for i in (1, 2)]
    source.write_text("".join(json.dumps(r) + "\n" for r in rows))
    replies = iter(["?", "s", "q"])
    assert label(source, target, lambda prompt: next(replies)) == 1
    assert label(source, target, lambda prompt: "u") == 0
    saved = [json.loads(line)["label"] for line in target.read_text().splitlines()]
    assert saved == ["supported", "unsupported"]
