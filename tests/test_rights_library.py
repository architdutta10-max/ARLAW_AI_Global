from app.scope import assess_scope


def test_education_article_question_is_in_scope():
    q = "which article should give freedom to persude any type of education in India"
    assert "legal_research" in assess_scope(q)["categories"]
