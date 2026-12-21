import pytest
from app.scope import is_science_query, assess_scope


@pytest.mark.parametrize("q", [
    "Explain photosynthesis", "What is quantum entanglement?", "How do black holes form?",
    "State Newton's second law", "What is the law of gravity?", "Balance this chemical equation",
    "How does DNA replication work?", "What is the periodic table?", "Explain science", "WATER FORMULA", "What is the chemical formula for water?", "The chemical formula for water is H\u2082O, one oxygen atom bonded to two hydrogen atoms", "What is H2O?", "Boiling point of water",
])
def test_science_is_declined(q):
    assert is_science_query(q)


@pytest.mark.parametrize("q", [
    "Is human cloning legal in India?", "Economics of climate change policy",
    "Can DNA evidence be used in court?", "Patent law for chemical inventions",
    "Who is liable for a vaccine injury?", "Explain price elasticity of demand",
    "What is bail?", "Water rights law in India", "Who regulates oxygen cylinder prices?", "Explain Article 21 of the Constitution",
])
def test_domain_questions_with_science_words_are_answered(q):
    assert not is_science_query(q)


def test_followup_inherits_science():
    msgs = [{"role": "user", "content": "Explain photosynthesis"}, {"role": "user", "content": "explain more"}]
    assert is_science_query("explain more", msgs)


def test_followup_in_law_conversation_is_not_science():
    msgs = [{"role": "user", "content": "What is bail?"}, {"role": "user", "content": "explain more"}]
    assert not is_science_query("explain more", msgs)
    assert assess_scope("What is bail?")["in_scope"]
