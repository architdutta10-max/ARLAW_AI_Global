import pytest

from app.scope import assess_scope


@pytest.mark.parametrize("question", [
    "The 103rd constitutional amendment and EWS quota",
    "Pros and Cons of 103rd Constitutional Amendment and EWS quota",
    "Explain the 103rd Amendment Act, 2019.",
    "Explain EWS reservation under Articles 15(6) and 16(6).",
    "Prepare a turncoat debate on the 103rd constitutional amendment and EWS quota.",
    "Prepare a neutral speaker's address on EWS reservation.",
    "Give a balanced constitutional analysis of the EWS quota in India.",
    "Is EWS reservation constitutional in India?",
    "Explain reservation for Economically Weaker Sections.",
    "Analyse affirmative action and equality under the Indian Constitution.",
    "Discuss the advantages and disadvantages of India's reservation policy.",
    "Write a conclusion on the 103rd Constitutional Amendment.",
])
def test_constitutional_and_ews_policy_questions_are_in_scope(question):
    result = assess_scope(question)
    assert result["in_scope"] is True, question
    assert "legal_research" in result["categories"], question


@pytest.mark.parametrize("question", [
    "Book a hotel reservation for tomorrow.",
    "Find a restaurant table reservation.",
    "Tell me a joke about a hotel booking.",
    "Write a fantasy story about dragons.",
    "Recommend a gaming laptop.",
])
def test_unrelated_questions_remain_out_of_scope(question):
    result = assess_scope(question)
    assert result["in_scope"] is False, question
