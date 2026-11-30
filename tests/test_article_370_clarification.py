from app.main import _is_explicit_indian_article_370_question


def test_article_370_of_india_is_not_ambiguous():
    assert _is_explicit_indian_article_370_question(
        "What is Article 370 of India?"
    )


def test_article_370_indian_constitution_is_recognised():
    assert _is_explicit_indian_article_370_question(
        "Explain Article 370 of the Indian Constitution."
    )


def test_article_370_jammu_and_kashmir_is_recognised():
    assert _is_explicit_indian_article_370_question(
        "Explain Article 370 of Jammu and Kashmir."
    )


def test_unqualified_article_370_is_not_auto_resolved_by_this_rule():
    assert not _is_explicit_indian_article_370_question(
        "What is Article 370?"
    )


def test_unrelated_article_is_not_auto_resolved():
    assert not _is_explicit_indian_article_370_question(
        "What is Article 21 of India?"
    )
