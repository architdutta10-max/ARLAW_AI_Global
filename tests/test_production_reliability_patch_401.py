import os

import pytest

from app.scope import assess_scope
from app.llm import classify_task, _generate_complete


@pytest.mark.parametrize("question", [
    "What is a price ceiling, and what happens when it is below equilibrium?",
    "A legal maximum price set below equilibrium is called what?",
    "What is the difference between microeconomics and macroeconomics?",
    "Which law states that additional satisfaction falls as consumption increases?",
    "Explain the law of diminishing marginal utility.",
])
def test_economics_prompts_are_in_scope_and_classified_consistently(question):
    scope = assess_scope(question)
    assert scope["in_scope"] is True
    assert "economics" in scope["categories"]
    assert classify_task(question) == "economics"


def test_legal_price_control_phrase_is_still_economics():
    scope = assess_scope("A legal minimum wage set above equilibrium creates what?")
    assert scope["in_scope"] is True
    assert scope["categories"] == ["economics"]


@pytest.mark.parametrize("question", [
    "Explain minimum wage under the Labour Code.",
    "Explain the legal regulation of price ceilings under the Essential Commodities Act.",
    "Explain competition law and cartel regulation.",
    "Explain Article 370 of the Constitution of India.",
])
def test_explicit_legal_questions_keep_legal_routing(question):
    assert "legal_research" in assess_scope(question)["categories"]
    assert classify_task(question) == "legal_research"


def test_generation_continues_up_to_configured_bound_and_reports_incomplete(monkeypatch):
    import app.llm as llm
    calls = []
    def fake_call(provider, payload):
        calls.append(payload)
        return {"answer": f"part-{len(calls)}", "provider": provider,
                "model": "test", "finish_reason": "length"}
    monkeypatch.setattr(llm, "_call_provider", fake_call)
    monkeypatch.setenv("ARLAW_MAX_CONTINUATIONS", "3")
    result = _generate_complete("groq", [{"role": "user", "content": "Explain Article 370"}])
    assert len(calls) == 4
    assert result["continuations"] == 3
    assert result["incomplete"] is True
    assert result["answer"].count("part-") == 4


def test_generation_stops_when_provider_finishes(monkeypatch):
    import app.llm as llm
    monkeypatch.setattr(llm, "_call_provider", lambda *_: {
        "answer": "Complete answer", "provider": "gemini", "model": "test",
        "finish_reason": "stop"})
    result = _generate_complete("gemini", [{"role": "user", "content": "Explain"}])
    assert result["incomplete"] is False
    assert result["continuations"] == 0


def test_generate_marks_exhausted_continuation_as_incomplete(monkeypatch):
    import app.llm as llm
    monkeypatch.setattr(llm, "provider_order", lambda _task: ["gemini"])
    monkeypatch.setattr(llm, "_generate_complete", lambda *_: {
        "provider": "gemini", "model": "test", "answer": "A partial legal analysis",
        "incomplete": True, "continuations": 4,
    })
    answer, error, meta = llm.generate(
        [{"role": "user", "content": "Explain Article 370"}],
        "ARLAW_ROUTED_TASK=legal_research\n[S1] official source excerpt",
        ["S1"],
    )
    assert error is None
    assert answer.startswith("INCOMPLETE RESPONSE")
    assert meta["incomplete"] is True
    assert "INCOMPLETE" in meta["quality_warning"]
