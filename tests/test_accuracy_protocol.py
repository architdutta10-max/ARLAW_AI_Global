from app.llm import SYSTEM
from app.scope import assess_scope


def test_protocol_is_in_system_prompt_and_request_is_in_scope():
    assert "[CITATION NEEDED" in SYSTEM
    assert assess_scope("You are a precision legal research engine covering Constitutional Law")["in_scope"]
