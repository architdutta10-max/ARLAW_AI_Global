from app.scope import assess_scope
from app.llm import classify_task
from app.main import _section_task


MOBILE_THEFT_QUESTION = (
    "A person dishonestly takes another person's mobile phone from a table "
    "without their consent, intending to keep it permanently. "
    "Identify the applicable provision and punishment."
)


def test_mobile_phone_theft_fact_pattern_is_in_scope():
    result = assess_scope(MOBILE_THEFT_QUESTION)
    assert result["in_scope"] is True
    assert "legal_research" in result["categories"]


def test_mobile_phone_theft_fact_pattern_routes_to_legal_research():
    assert classify_task(MOBILE_THEFT_QUESTION) == "legal_research"


def test_mobile_phone_theft_section_routing_uses_legal_research():
    assert _section_task(MOBILE_THEFT_QUESTION) == "legal_research"


def test_named_criminal_offence_is_in_scope():
    question = "Explain the essential ingredients and punishment for theft."
    assert assess_scope(question)["in_scope"] is True
    assert classify_task(question) == "legal_research"


def test_missing_phone_without_criminal_facts_is_not_automatically_legal():
    question = "My phone is missing. How can I locate it?"
    assert assess_scope(question)["in_scope"] is False
    assert classify_task(question) == "general"


def test_ordinary_phone_use_is_not_automatically_legal():
    question = "I took my phone to school today."
    assert assess_scope(question)["in_scope"] is False
    assert classify_task(question) == "general"
