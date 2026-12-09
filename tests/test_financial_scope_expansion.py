import pytest

from app.scope import assess_scope

@pytest.mark.parametrize("question", [
    "What is union trade?",
    "What is a trade union?",
    "Explain international trade.",
    "What is domestic trade?",
    "What is banking?",
    "How does a commercial bank work?",
    "Explain personal finance.",
    "What is corporate finance?",
    "How does the stock market work?",
    "Explain investment risk.",
    "What are mutual funds?",
    "What is inflation?",
    "Explain GDP.",
    "What is monetary policy?",
    "What is fiscal policy?",
    "Explain balance of payments.",
    "What are imports and exports?",
    "What is insurance?",
    "Explain working capital.",
    "What is financial accounting?",
    "What is GST?",
    "What is taxation?",
    "What is labour economics?",
    "Explain collective bargaining.",
])
def test_financial_and_economic_questions_are_in_scope(question):
    result = assess_scope(question)
    assert result["in_scope"] is True, question

@pytest.mark.parametrize("question", [
    "Tell me a joke.",
    "Write a fantasy story about dragons.",
    "What is the best video game?",
])
def test_unrelated_questions_remain_out_of_scope(question):
    result = assess_scope(question)
    assert result["in_scope"] is False, question


@pytest.mark.parametrize("question", [
    "What is the law of demand?",
    "Explain the law of supply.",
    "What is a duopoly market?",
    "What is monopoly?",
    "Explain oligopoly market structure.",
    "What is perfect competition?",
    "Explain market equilibrium.",
    "What is price elasticity of demand?",
    "Explain scarcity and opportunity cost.",
    "What are the factors of production?",
    "Explain marginal utility.",
    "What are economies of scale?",
    "Explain production possibility curve.",
])
def test_core_economics_questions_are_in_scope(question):
    result = assess_scope(question)
    assert result["in_scope"] is True, question
    assert "economics" in result["categories"], question
