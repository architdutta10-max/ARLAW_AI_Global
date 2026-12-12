"""Regression tests for multi-section economics evidence association."""

from app.main import _interleave_hits_by_question, _section_task


def test_legal_maximum_price_is_economics_not_legal_research():
    assert _section_task("A legal maximum price set below equilibrium is called what?") == "economics"


def test_legal_minimum_wage_is_economics_not_legal_research():
    assert _section_task("A legal minimum wage set above equilibrium creates what?") == "economics"


def test_explicit_labour_code_reference_remains_legal():
    assert _section_task("What does the Labour Code provide about minimum wages?") == "legal_research"


def test_restarted_question_numbers_use_unique_section_ids_for_interleaving():
    hits = [
        {"id": 1, "matched_questions": [1], "matched_question_ids": [1]},
        {"id": 2, "matched_questions": [1], "matched_question_ids": [6]},
        {"id": 3, "matched_questions": [2], "matched_question_ids": [2]},
    ]
    ordered = _interleave_hits_by_question(hits)
    assert [item["id"] for item in ordered] == [1, 3, 2]


def test_same_display_question_number_does_not_merge_distinct_sections():
    hits = [
        {"id": 10, "matched_questions": [1], "matched_question_ids": [1]},
        {"id": 20, "matched_questions": [1], "matched_question_ids": [6]},
    ]
    ordered = _interleave_hits_by_question(hits)
    assert len(ordered) == 2
    assert ordered[0]["matched_question_ids"] != ordered[1]["matched_question_ids"]
