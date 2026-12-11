from app.main import _split_numbered_questions_fallback


def test_splits_twenty_plain_numbered_questions():
    prompt = "\n".join(
        f"{i}. Economics question number {i}?"
        for i in range(1, 21)
    )

    sections = _split_numbered_questions_fallback(prompt)

    assert len(sections) == 20
    assert [s["number"] for s in sections] == list(range(1, 21))
    assert "question number 1" in sections[0]["text"].lower()
    assert "question number 20" in sections[-1]["text"].lower()


def test_supports_markdown_escaped_numbering_and_wrapped_questions():
    prompt = (
        "Economics\n"
        "1\\. Which law explains diminishing marginal utility?\n"
        "Explain its basic assumption.\n"
        "2\\. What does ceteris paribus mean?\n"
    )

    sections = _split_numbered_questions_fallback(prompt)

    assert len(sections) == 2
    assert sections[0]["number"] == 1
    assert "basic assumption" in sections[0]["text"]
    assert sections[1]["number"] == 2
    assert "ceteris paribus" in sections[1]["text"].lower()


def test_does_not_split_nonsequential_numbered_text():
    prompt = "2. Second item\n4. Fourth item"

    assert _split_numbered_questions_fallback(prompt) == []


def test_does_not_split_ordinary_prose():
    prompt = (
        "The first point is important.\n"
        "The second point is also important."
    )

    assert _split_numbered_questions_fallback(prompt) == []
