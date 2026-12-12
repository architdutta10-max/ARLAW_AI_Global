from app.main import _contextual_research_query

def test_remaining_questions_recovers_original_numbered_prompt():
    original = """
    Indian Constitution:
    1. Explain Article 14.
    2. Explain Article 19.
    3. Explain Article 21.

    Article 370:
    4. Explain Article 370.
    5. Explain the Supreme Court judgment.
    """
    messages = [
        {"role": "user", "content": original},
        {"role": "assistant", "content": "I answered the first questions."},
        {"role": "user", "content": "solve the remaining 10 questions based on instructions"},
    ]
    assert _contextual_research_query(
        messages[-1]["content"], messages
    ).strip() == original.strip()


def test_fix_follow_up_recovers_original_numbered_prompt():
    original = """
    Legal Research:
    1. Explain Article 32.
    2. Explain Article 226.
    """
    messages = [
        {"role": "user", "content": original},
        {"role": "assistant", "content": "Previous answer."},
        {"role": "user", "content": "please fix them at once"},
    ]
    assert _contextual_research_query(
        messages[-1]["content"], messages
    ).strip() == original.strip()


def test_new_unrelated_question_is_not_replaced_by_old_prompt():
    original = """
    Legal Research:
    1. Explain Article 32.
    2. Explain Article 226.
    """
    messages = [
        {"role": "user", "content": original},
        {"role": "assistant", "content": "Previous answer."},
        {"role": "user", "content": "What is the weather today?"},
    ]
    assert _contextual_research_query(
        messages[-1]["content"], messages
    ) == "What is the weather today?"


def test_single_question_follow_up_can_recover_substantial_research_prompt():
    original = (
        "Please provide a detailed legal research analysis of the Indian "
        "Constitution, including the relevant articles, judicial decisions, "
        "statutory interpretation, jurisdiction and applicable legal principles. "
    ) * 2
    messages = [
        {"role": "user", "content": original},
        {"role": "assistant", "content": "Previous answer."},
        {"role": "user", "content": "continue"},
    ]
    assert _contextual_research_query(
        messages[-1]["content"], messages
    ).strip() == original.strip()

