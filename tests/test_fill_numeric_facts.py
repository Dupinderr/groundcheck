import json
import sqlite3

from scripts.fill_numeric_facts import fill


def test_values_come_from_the_database(tmp_path):
    database = tmp_path / "x.db"
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE t (v REAL)")
        db.executemany("INSERT INTO t VALUES (?)", [(1.5,), (2.5,)])
    facts = [
        {"name": "max", "value": 999, "sql": "SELECT MAX(v) FROM t"},
        {"name": "two rows", "value": None, "sql": "SELECT v FROM t"},
        {"name": "write", "value": None, "sql": "DELETE FROM t"},
    ]
    dataset = tmp_path / "d.jsonl"
    dataset.write_text(json.dumps({"id": "a", "numeric_facts": facts}) + "\n")
    lines, problems = fill(dataset, database)
    assert json.loads(lines[0])["numeric_facts"][0]["value"] == 2.5
    assert len(problems) == 2
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT COUNT(*) FROM t").fetchone() == (2,)
