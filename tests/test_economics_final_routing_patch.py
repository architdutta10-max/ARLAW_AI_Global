import pytest

from app.llm import classify_task


@pytest.mark.parametrize("question", [
    "Which law states that additional satisfaction falls as consumption increases?",
    "What is the Latin term for other things remaining equal?",
    "A legal maximum price set below equilibrium is called what?",
    "A legal minimum wage set above equilibrium creates what?",
    "In the Law of Variable Proportions, when Marginal Product becomes negative, what happens to Total Product?",
    "What were the LPG reforms of 1991?",
    "What was the Industrial Policy Resolution of 1956?",
    "What is NITI Aayog?",
    "What is the informal or unorganised sector?",
    "What is sustainable development?",
    "What is the census method?",
    "What is the arithmetic mean?",
    "What is the median?",
    "What is Karl Pearson's coefficient of correlation?",
    "What is a reference year?",
])
def test_economics_question_routes_to_economics(question):
    assert classify_task(question) == "economics"


@pytest.mark.parametrize("question", [
    "Explain minimum wage under the Labour Code.",
    "Explain the legal regulation of price ceilings under the Essential Commodities Act.",
    "Explain competition law and cartel regulation.",
    "What does Article 370 of the Constitution of India provide?",
])
def test_explicit_legal_questions_remain_legal(question):
    assert classify_task(question) == "legal_research"


def test_plain_ceteris_paribus_phrase_routes_to_economics():
    assert classify_task("What is the Latin term for other things remaining equal?") == "economics"
