import pytest

from app.llm import classify_task


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        (
            "Which law states that additional satisfaction falls as consumption increases?",
            "economics",
        ),
        (
            "Explain the law of variable proportions and marginal product.",
            "economics",
        ),
        (
            "What is the economic meaning of a Giffen good?",
            "economics",
        ),
        (
            "Explain the legal regulation of Giffen goods.",
            "legal_research",
        ),
        (
            "Explain the statutory treatment of minimum wages.",
            "legal_research",
        ),
        (
            "Explain the statutory regulation of Giffen goods.",
            "legal_research",
        ),
        (
            "Explain minimum wage under labour legislation.",
            "legal_research",
        ),
        (
            "What does Article 370 of the Constitution of India provide?",
            "legal_research",
        ),
    ],
)
def test_legal_economics_routing_precedence(question, expected):
    assert classify_task(question) == expected


def test_act_as_instruction_does_not_trigger_legal_research():
    assert classify_task(
        "Act as a friendly tutor and explain photosynthesis"
    ) == "general"
