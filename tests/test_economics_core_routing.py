"""Regression tests for core economics task classification."""

import pytest
from app.llm import classify_task


@pytest.mark.parametrize("question", [
    "What is the law of demand?",
    "Explain the law of supply.",
    "What is a duopoly market?",
    "What is monopoly?",
    "Explain oligopoly.",
    "What is market equilibrium?",
    "Explain price elasticity of demand.",
    "What is opportunity cost?",
    "Explain scarcity.",
    "What are factors of production?",
    "Explain perfect competition.",
])
def test_core_economics_routes_to_economics_specialist(question):
    assert classify_task(question) == "finance_tax"


def test_legal_competition_question_remains_legal():
    assert classify_task(
        "Explain competition law and abuse of dominant position."
    ) == "legal_research"


@pytest.mark.parametrize("question", [
    "What is the law of demand?",
    "Explain the law of supply.",
    "Explain the law of demand in economics.",
    "Explain the law of supply with an example.",
])
def test_economic_laws_route_to_economics_specialist(question):
    assert classify_task(question) == "finance_tax"


@pytest.mark.parametrize("question", [
    "Explain the law of demand under the Competition Act.",
    "Explain the law of supply under the Sale of Goods Act.",
    "Explain competition law and abuse of dominant position.",
    "What is the law governing monopolies in India?",
])
def test_separate_legal_references_remain_legal(question):
    assert classify_task(question) == "legal_research"
