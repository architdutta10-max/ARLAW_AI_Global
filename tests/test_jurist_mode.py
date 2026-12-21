from app.scope import assess_scope


def test_jurist_questions_are_in_scope():
    for question in ["How does the ICJ treat provisional measures?", "Compare BNS and IPC on theft"]:
        assert assess_scope(question)["in_scope"]
