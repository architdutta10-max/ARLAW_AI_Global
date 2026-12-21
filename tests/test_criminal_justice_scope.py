import pytest
from app.scope import assess_scope


@pytest.mark.parametrize("question", [
    "What is the role of parole?", "How does plea bargaining work?",
    "Explain criminology", "What is restorative justice?",
    "Can a victim appeal an acquittal?", "My neighbour hit me, what can I do?",
    "Someone hacked my account",
])
def test_criminal_justice_is_in_scope(question):
    result = assess_scope(question)
    assert result["in_scope"] and "legal_research" in result["categories"]


@pytest.mark.parametrize("question", ["How to cook rice", "Who won the cricket match?"])
def test_unrelated_stays_out(question):
    assert not assess_scope(question)["in_scope"]
