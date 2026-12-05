"""Runs inside the finance app's virtualenv; the retrieved context is the SQL and its rows."""

import os
import sys

from protocol import serve

sys.path.insert(0, sys.argv[1])

import data_agent  # noqa: E402

# Opt-in: evaluate the app on another model, for example after Groq retires the one it names.
# It changes the system under test, so every result records which model answered.
if os.getenv("FINANCE_MODEL"):
    data_agent.MODEL = os.environ["FINANCE_MODEL"]


def render_rows(result):
    """Return (column header, value lines)."""
    rows = result["rows"]
    if not rows:
        return "", "no rows returned"
    header = list(rows[0])
    lines = [" | ".join(str(row[column]) for column in header) for row in rows]
    if result.get("truncated"):
        lines.append(f"(first {len(rows)} of {result['row_count']} rows)")
    return " | ".join(header), "\n".join(lines)


def answer(question):
    result = data_agent.query_financial_data(question, explain=True)
    meta = {"sql": result["sql"], "model": data_agent.MODEL}
    if not result["ok"]:
        return {
            # The raw error stays in meta: its text and links are not claims by the app.
            "answer": "I couldn't answer this: the generated SQL failed.",
            "contexts": [],
            "meta": {**meta, "sql_error": result["error"]},
        }
    header, values = render_rows(result)
    context = {
        "id": "sql_result",
        "text": f"SQL: {result['sql']}\nResult:\n{header}\n{values}",
        # Values only: an unaliased column header can repeat literals from the query.
        "numeric_text": values,
        "source": "stocks_with_features",
    }
    return {
        "answer": result["answer"],
        "contexts": [context],
        "meta": {**meta, "row_count": result["row_count"]},
    }


serve(answer)
