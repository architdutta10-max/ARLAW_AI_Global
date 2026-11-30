import pytest

from app.ambiguity import clarification_for


@pytest.mark.parametrize(
    "question,jurisdiction",
    [
        ("What is Article 370 of India?", "GLOBAL"),
        ("Explain Article 370 of Jammu and Kashmir.", "GLOBAL"),
        ("What is Article 370?", "IN"),
        ("Explain Article 21 of the Indian Constitution.", "GLOBAL"),
        ("What is Article 21?", "IN"),
        ("Explain Article 14 and equality before law.", "IN"),
        ("Explain Article 32 and writ jurisdiction.", "IN"),
    ],
)
def test_recognises_high_confidence_indian_constitution_articles(question, jurisdiction):
    assert clarification_for(question, jurisdiction) is None


@pytest.mark.parametrize(
    "question,jurisdiction",
    [
        ("What is Section 302?", "IN"),
        ("Explain Article 21.", "GLOBAL"),
        ("What does Section 10 provide?", "GLOBAL"),
        ("Explain Article 370.", "GLOBAL"),
    ],
)
def test_still_clarifies_genuinely_ambiguous_provisions(question, jurisdiction):
    result = clarification_for(question, jurisdiction)
    assert result is not None
    assert result["code"] == "ambiguous_legal_provision"


def test_explicitly_named_instrument_needs_no_clarification():
    assert clarification_for("Explain Article 21 of the Constitution of India.") is None


def test_non_constitutional_limitation_context_is_not_auto_mapped():
    result = clarification_for("What is Article 21 concerning the limitation period?", "IN")
    assert result is not None
    assert result["code"] == "ambiguous_legal_provision"


def test_section_numbers_are_not_assumed_to_be_constitutional_articles():
    result = clarification_for("What is Section 21?", "IN")
    assert result is not None
    assert result["code"] == "ambiguous_legal_provision"


def test_agenda_number_safeguard_is_preserved():
    result = clarification_for("What is Agenda 12?")
    assert result is not None
    assert result["code"] == "ambiguous_agenda_reference"


def test_resolution_number_safeguard_is_preserved():
    result = clarification_for("Explain Resolution 123.")
    assert result is not None
    assert result["code"] == "ambiguous_resolution_reference"
