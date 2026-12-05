"""Runs inside the mythology app's virtualenv and records what its retriever returned."""

import hashlib
import sys

from protocol import serve

sys.path.insert(0, sys.argv[1])

import rag_core  # noqa: E402

retrieved = []
queries = []
_search = rag_core.vectorstore.similarity_search


def _recording_search(query, *args, **kwargs):
    documents = _search(query, *args, **kwargs)
    queries.append(query)
    retrieved.extend(documents)
    return documents


# The agent's retriever tool ends up here; wrapping it needs no change to the app.
rag_core.vectorstore.similarity_search = _recording_search


def answer(question):
    retrieved.clear()
    queries.clear()
    tool_calls = []
    text = rag_core.ask(question, on_tool_call=lambda name, scope: tool_calls.append(name))
    contexts = {}
    for doc in retrieved:  # call order, then rank; repeated chunks kept once
        source = doc.metadata.get("source", "unknown")
        digest = hashlib.sha1(doc.page_content.encode()).hexdigest()[:12]
        chunk_id = doc.id or f"{source}::{digest}"
        contexts.setdefault(chunk_id, {"id": chunk_id, "text": doc.page_content, "source": source})
    return {
        "answer": str(text),
        "contexts": list(contexts.values()),
        "meta": {
            "tool_called": bool(tool_calls),
            "queries": list(queries),
            "model": rag_core.MODEL,
        },
    }


serve(answer)
