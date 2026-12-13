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


def test_research_parser_handles_zero_width_prefixes_and_restarted_section_numbers():
    from app.main import _split_research_sections

    prompt = (
        "Constitutional law\n"
        "\u200b1. Which article protects life and personal liberty?\n"
        "\ufeff2. What is judicial review?\n"
        "Economics\n"
        "\u200b1. What is a census?\n"
        "2. What is the median?"
    )
    sections = _split_research_sections(prompt)

    assert [section["number"] for section in sections] == [1, 2, 1, 2]
    assert "life and personal liberty" in sections[0]["title"].lower()
    assert "judicial review" in sections[1]["title"].lower()
    assert "census" in sections[2]["title"].lower()


def test_does_not_split_nonsequential_numbered_text():
    prompt = "2. Second item\n4. Fourth item"

    assert _split_numbered_questions_fallback(prompt) == []


def test_does_not_split_ordinary_prose():
    prompt = (
        "The first point is important.\n"
        "The second point is also important."
    )

    assert _split_numbered_questions_fallback(prompt) == []



def test_evidence_is_interleaved_across_questions_before_context_packing():
    from app.main import _interleave_hits_by_question

    hits = [
        {"id": 1, "_dedupe_key": ("IN", 1), "matched_questions": [1]},
        {"id": 2, "_dedupe_key": ("IN", 2), "matched_questions": [1]},
        {"id": 3, "_dedupe_key": ("IN", 3), "matched_questions": [1]},
        {"id": 4, "_dedupe_key": ("IN", 4), "matched_questions": [2]},
        {"id": 5, "_dedupe_key": ("IN", 5), "matched_questions": [2]},
        {"id": 6, "_dedupe_key": ("IN", 6), "matched_questions": [3]},
    ]

    ordered = _interleave_hits_by_question(hits)

    assert [hit["id"] for hit in ordered] == [1, 4, 6, 2, 5, 3]


def test_shared_evidence_is_not_duplicated_when_interleaving():
    from app.main import _interleave_hits_by_question

    shared = {
        "id": 1, "_dedupe_key": ("IN", 1), "matched_questions": [1, 2, 3]
    }
    other = {
        "id": 2, "_dedupe_key": ("IN", 2), "matched_questions": [2]
    }

    ordered = _interleave_hits_by_question([shared, other])

    assert [hit["id"] for hit in ordered] == [1, 2]
