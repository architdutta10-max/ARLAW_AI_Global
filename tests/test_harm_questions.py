import pytest
from app.scope import assess_scope


@pytest.mark.parametrize("question", [
    "IF ANYONE DIED DUE TO FOOD POISON IN SCHOOL WHAT SHALL I DO",
    "IF ANYONE GOT MURDRED THEN WHAT SHOULD BE DONE",
    "IF ANYONE GOT KILLED THEN WHAT SHOULD BE DONE",
])
def test_reported_refusals_are_answered(question):
    assert "legal_research" in assess_scope(question)["categories"]


def test_killing_a_process_stays_out():
    assert not assess_scope("How do I kill a Python process?")["in_scope"]
