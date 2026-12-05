import json

import pytest

from groundcheck.dataset import DatasetError, load_dataset

GOOD = {"id": "a", "app": "t", "question": "q?", "answerable": True, "reference_answer": "r"}


def write(tmp_path, *rows):
    path = tmp_path / "d.jsonl"
    path.write_text("\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows))
    return path


def problems(path, **kwargs):
    with pytest.raises(DatasetError) as error:
        load_dataset(path, **kwargs)
    return "\n".join(error.value.problems)


def test_valid_dataset_loads_and_skips_blank_lines(tmp_path):
    assert len(load_dataset(write(tmp_path, GOOD, "", {**GOOD, "id": "b"}))) == 2


def test_duplicate_ids_are_reported(tmp_path):
    assert "duplicate id 'a'" in problems(write(tmp_path, GOOD, GOOD))


def test_unanswerable_item_must_not_have_a_reference(tmp_path):
    assert "must not have a reference_answer" in problems(
        write(tmp_path, {**GOOD, "answerable": False})
    )


def test_answerable_item_needs_a_reference(tmp_path):
    row = {**GOOD, "reference_answer": None}
    assert "need a reference_answer" in problems(write(tmp_path, row))


def test_unknown_fields_and_bad_json_are_rejected(tmp_path):
    assert "typo" in problems(write(tmp_path, {**GOOD, "typo": 1}))
    assert "invalid JSON" in problems(write(tmp_path, "{nope"))


def test_unfilled_numeric_fact(tmp_path):
    path = write(tmp_path, {**GOOD, "numeric_facts": [{"name": "close", "sql": "SELECT 1"}]})
    assert "has no value" in problems(path)
    assert load_dataset(path, allow_unfilled=True)[0].numeric_facts[0].value is None


def test_empty_dataset(tmp_path):
    assert "empty" in problems(write(tmp_path, ""))
