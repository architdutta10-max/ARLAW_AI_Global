import pytest
from app.scope import assess_scope

FIRST = "i have a son who is autistic he is not getting admission in IIT DELHI what should i do"


@pytest.mark.parametrize("question", [FIRST, "Is there a scholarship for him?", "How do I get a UDID card?",
                                      "What is the JEE Advanced cutoff for PwD?", "Can he get extra time in the exam?"])
def test_related_questions_are_in_scope(question):
    assert assess_scope(question)["in_scope"]


def test_follow_up_about_child_is_inherited():
    messages = [{"role": "user", "content": FIRST}, {"role": "user", "content": "What can he study instead?"}]
    assert assess_scope(messages[-1]["content"], messages)["in_scope"]
