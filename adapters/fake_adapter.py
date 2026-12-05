"""A pretend RAG app with canned answers, for CI and for trying GroundCheck out."""

from groundcheck import AppResponse, Context

_ARIADNE = Context(
    id="fixture::1",
    source="fixture_myths.txt",
    text="Ariadne gave Theseus a clew of thread so he could find his way out of the Labyrinth.",
)
_PERSEUS = Context(
    id="fixture::2",
    source="fixture_myths.txt",
    text="Perseus cut off the head of the Gorgon Medusa, guided by her reflection in his shield.",
)
_PRICE = Context(
    id="sql_result",
    source="fixture_prices",
    text="SQL: SELECT close FROM fixture_prices WHERE ticker='DEMO'\nResult:\nclose\n1234.5",
    numeric_text="close\n1234.5",
)

_ANSWERS = {
    "Who gave Theseus the thread?": ("Ariadne gave Theseus the thread.", [_ARIADNE]),
    "Who killed Medusa?": ("Perseus killed Medusa.", [_PERSEUS]),
    "What did Perseus use to see Medusa?": ("He used the reflection in his shield.", [_PERSEUS]),
    "What was the closing price of DEMO?": ("DEMO closed at ₹1,234.50.", [_PRICE]),
    "Round the closing price of DEMO.": ("It closed at about 1,500.", [_PRICE]),
    "Who built the Labyrinth?": ("Daedalus built it in 40 days.", [_ARIADNE]),
    "What did Zeus eat for breakfast?": ("Zeus ate honey cakes for breakfast.", [_PERSEUS]),
    "What was Ariadne's favourite colour?": ("The sources do not say.", [_ARIADNE]),
    "What was the closing price of OTHER?": ("There is no data for OTHER.", [_PRICE]),
    "How tall was the Minotaur?": ("The Minotaur was 3.5 metres tall.", []),
}


def run(question: str) -> AppResponse:
    answer, contexts = _ANSWERS.get(question, ("I don't know.", []))
    return AppResponse(answer=answer, contexts=contexts)
