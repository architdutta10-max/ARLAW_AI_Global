from app.scope import assess_scope


def test_next_continues_a_study_session():
    messages = [{"role": "user", "content": "Teach me the Preamble for judiciary exam"}, {"role": "user", "content": "Next"}]
    assert assess_scope("Next", messages)["in_scope"]
