from app.ambiguity import clarification_for


def test_article_3_in_india_needs_no_clarification():
    assert clarification_for("Does an Art 3 Bill need the President's recommendation?", "IN") is None


def test_article_3_elsewhere_still_asks():
    assert clarification_for("What does Article 3 say?", "GLOBAL") is not None
