from app import llm


def test_provider_order_filters_unknown_and_respects_enabled_providers(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "ollama,unknown,groq")
    assert llm.provider_order() == ["groq"]


def test_ollama_can_be_primary_without_groq_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("OLLAMA_ENABLED", "true")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "ollama,groq")
    assert llm.provider_order() == ["ollama"]


def test_groq_only_provider_failure_is_reported(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    monkeypatch.setattr(llm, "PROVIDERS", {
        "groq": lambda payload: (_ for _ in ()).throw(RuntimeError("offline")),
    })
    answer, error, meta = llm.generate([{"role": "user", "content": "Explain contract law"}])
    assert answer is None
    assert "All configured AI providers failed" in error
    assert meta["provider"] is None


def test_generate_reports_all_provider_failures(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "groq")
    monkeypatch.setattr(llm, "PROVIDERS", {"groq": lambda payload: (_ for _ in ()).throw(RuntimeError("offline"))})
    answer, error, meta = llm.generate([{"role": "user", "content": "test"}])
    assert answer is None
    assert "All configured AI providers failed" in error
    assert meta["provider"] is None


def test_task_classification():
    assert llm.classify_task("Explain GST tax for FY 2025") == "finance_tax"
    assert llm.classify_task("Translate this paragraph into Hindi") == "translation"
    assert llm.classify_task("How do I file a civil suit?") == "civil_procedure"
    assert llm.classify_task("Explain constitutional law") == "legal_research"


def test_task_specific_provider_route(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "groq,ollama")
    monkeypatch.setenv("OLLAMA_ENABLED", "true")
    monkeypatch.setenv("ARLAW_ROUTE_FINANCE_TAX", "ollama,groq")
    assert llm.provider_order("finance_tax") == ["ollama", "groq"]
    assert llm.provider_order("general") == ["groq", "ollama"]


def test_citation_validation_flags_unknown_labels():
    result = llm.validate_citations("See [S1] and [S4].", ["S1", "S2"])
    assert result["valid"] == ["S1"]
    assert result["invalid"] == ["S4"]
    assert result["status"] == "invalid_reference"


def test_generate_includes_task_and_citation_metadata(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "groq")
    monkeypatch.setenv("ARLAW_MULTI_MODEL_REVIEW", "false")
    monkeypatch.setattr(llm, "PROVIDERS", {"groq": lambda payload: ("Use [S1] as authority.", "test-model")})
    answer, error, meta = llm.generate([{"role": "user", "content": "Explain contract law"}], "[S1] Act excerpt", ["S1"])
    assert error is None
    assert "[S1]" in answer
    assert meta["task"] == "legal_research"
    assert meta["citation_validation"]["valid"] == ["S1"]


def test_generate_repairs_unavailable_citation_labels(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []

    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return "The rule is described here [S9].", "test-model"
        return "The rule is described here [S1].", "test-model"

    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate(
        [{"role": "user", "content": "Explain a legal rule"}],
        "[S1] Official excerpt", ["S1"],
    )

    assert error is None
    assert answer.endswith("[S1].")
    assert meta["citation_repair_attempted"] is True
    assert meta["citation_repaired"] is True
    assert meta["citation_validation"]["invalid"] == []
    assert len(calls) == 2


def test_generate_marks_unrepaired_citation_labels_unverified(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    monkeypatch.setattr(
        llm, "PROVIDERS",
        {"groq": lambda payload: ("The rule is described here [S9].", "test-model")},
    )
    answer, error, meta = llm.generate(
        [{"role": "user", "content": "Explain a legal rule"}],
        "[S1] Official excerpt", ["S1"],
    )

    assert error is None
    assert "〔UNVERIFIED CITATION S9〕" in answer
    assert meta["citation_validation"]["invalid"] == []
    assert meta["citation_validation"]["invalid_labels_marked_unverified"] == ["S9"]
    assert "marked in the answer" in meta["quality_warning"]


def test_numbered_question_count_handles_repeated_sections_and_zero_width_prefix():
    request = """Topic one
1. First question?
2. Second question?
Topic two
\u200b1. Third question?
2. Fourth question?"""
    answer = """**1. First question?**
Answer one.

**2. Second question?**
Answer two.

**1. Third question?**
Answer three.

**2. Fourth question?**
Answer four."""

    assert llm._numbered_question_count(request) == 4
    assert llm._numbered_question_count(answer) == 4


def test_question_coverage_uses_recovered_original_once():
    prompt = (
        "FOLLOW-UP TO THE ORIGINAL RESEARCH REQUEST.\n"
        "ORIGINAL RESEARCH REQUEST:\n"
        "1. First question?\n2. Second question?"
        "\n\nFOLLOW-UP INSTRUCTION:\n"
        "Answer these same 2 questions again:\n1. First question?\n2. Second question?"
    )
    assert llm._numbered_question_sequence(llm._coverage_request_text(prompt)) == [1, 2]


def test_numbered_answer_quality_detects_question_misread_as_truncated():
    answer = (
        "20. Does a Giffen good have an upward or downward demand curve?\n\n"
        "The question appears incomplete. If referring to Giffen goods, demand is unusual."
    )
    assert llm._misinterpreted_question_numbers(answer) == [20]


def test_article_370_instrument_confusion_guard():
    question = "What did the 2019 Article 370 declaration provide?"
    wrong = (
        "The 2019 declaration (Constitution (Application to Jammu and Kashmir) Order, 2019) "
        "provided that Article 370 would cease to operate."
    )
    correct = "C.O. 273 was the separate declaration under Article 370(3)."
    correct_with_both = "C.O. 273 was the 6 August declaration; C.O. 272 was the 5 August Application Order."
    pasted_wrong_title = (
        "The declaration is Constitution (Application to Jammu and Kashmir) Order, 2019 - Order No. 273."
    )
    assert llm._article370_instrument_confusion(question, wrong)
    assert llm._article370_instrument_confusion(
        "What was the number of the separate Presidential declaration issued on 6 August 2019 under Article 370(3)?",
        pasted_wrong_title,
    )
    assert not llm._article370_instrument_confusion(question, correct)
    assert not llm._article370_instrument_confusion(question, correct_with_both)


def test_article_370_sovereignty_guard_detects_wrong_holding():
    question = "Did the Supreme Court hold Jammu and Kashmir retained internal sovereignty after accession?"
    wrong = (
        "The Court held that Jammu and Kashmir retained limited internal sovereignty after accession; "
        "it was not fully merged with the Indian Union. [S3]"
    )
    correct = "No. The Court held that Jammu and Kashmir retained no element of internal sovereignty. [S3]"
    assert llm._article370_sovereignty_contradiction(question, wrong)
    assert not llm._article370_sovereignty_contradiction(question, correct)


def test_generate_retries_when_numbered_questions_are_omitted(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    request = """Topic one
1. First question?
2. Second question?
Topic two
1. Third question?"""

    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return "1. First answer.\n\n2. Second answer.", "test-model"
        return "1. First answer.\n\n2. Second answer.\n\n1. Third answer.", "test-model"

    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate([{"role": "user", "content": request}])

    assert error is None
    assert llm._numbered_question_count(answer) == 3
    assert meta["question_coverage"] == {
        "requested": 3, "numbered_items_returned": 3,
        "numbering_matches": True, "misinterpreted_items": [], "complete": True,
    }
    assert meta["question_coverage_repaired"] is True
    assert len(calls) == 2


def test_generate_warns_if_numbered_question_omission_persists(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    request = "1. First question?\n2. Second question?\n3. Third question?"
    answer = "1. First answer.\n\n2. Second answer."
    monkeypatch.setattr(llm, "PROVIDERS", {"groq": lambda payload: (answer, "test-model")})

    result, error, meta = llm.generate([{"role": "user", "content": request}])

    assert error is None
    assert result == answer
    assert meta["question_coverage"]["complete"] is False
    assert "INCOMPLETE ANSWER" in meta["quality_warning"]


def test_generate_retries_when_a_complete_question_is_misread_as_truncated(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    request = "1. First question?\n2. Does a Giffen good have an upward-sloping demand curve?"

    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return (
                "1. First answer.\n\n2. Does a Giffen good have an upward-sloping demand curve?\n"
                "The question appears incomplete. If referring to Giffen goods, demand is unusual.",
                "test-model",
            )
        return "1. First answer.\n\n2. A Giffen good has an upward-sloping demand curve.", "test-model"

    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate([{"role": "user", "content": request}])

    assert error is None
    assert "upward-sloping demand curve" in answer
    assert meta["question_coverage"]["complete"] is True
    assert meta["question_coverage_repaired"] is True
    assert len(calls) == 2


def test_generate_repairs_article_370_instrument_conflation(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    request = "1. What did the 2019 Article 370 declaration provide?"

    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return (
                "1. The 2019 declaration (Constitution (Application to Jammu and Kashmir) Order, 2019) "
                "made Article 370 inoperative.", "test-model",
            )
        return "1. C.O. 273 was the separate Presidential declaration under Article 370(3).", "test-model"

    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate([{"role": "user", "content": request}])

    assert error is None
    assert "C.O. 273" in answer
    assert meta["question_coverage"]["complete"] is True
    assert meta["question_coverage_repaired"] is True
    assert len(calls) == 2


def test_generate_repairs_article_370_declaration_title_from_reported_output(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    request = (
        "1. What was the number of the separate Presidential declaration issued on 6 August 2019 "
        "under Article 370(3)?"
    )

    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return (
                "1. The declaration is Constitution (Application to Jammu and Kashmir) Order, 2019 - Order No. 273.",
                "test-model",
            )
        return "1. The separate Presidential declaration was C.O. 273 under Article 370(3).", "test-model"

    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate([{"role": "user", "content": request}])

    assert error is None
    assert "separate Presidential declaration was C.O. 273" in answer
    assert meta["question_coverage"]["complete"] is True
    assert meta["question_coverage_repaired"] is True
    assert len(calls) == 2


def test_generate_repairs_article_370_internal_sovereignty_reversal(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    request = "1. Did the Supreme Court hold that Jammu and Kashmir retained internal sovereignty after accession?"

    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return (
                "1. The Court held that Jammu and Kashmir retained limited internal sovereignty after accession. [S3]",
                "test-model",
            )
        return (
            "1. No. The Court held that Jammu and Kashmir retained no element of internal sovereignty after accession. [S3]",
            "test-model",
        )

    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate(
        [{"role": "user", "content": request}], source_labels=["S3"]
    )

    assert error is None
    assert "retained no element of internal sovereignty" in answer
    assert meta["question_coverage"]["complete"] is True
    assert meta["question_coverage_repaired"] is True
    assert len(calls) == 2


def test_generate_repairs_repeated_numbering(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    request = "1. First question?\n2. Second question?\n3. Third question?"

    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return "1. First answer.\n1. Second answer.\n1. Third answer.", "test-model"
        return "1. First answer.\n2. Second answer.\n3. Third answer.", "test-model"

    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate([{"role": "user", "content": request}])

    assert error is None
    assert llm._numbered_question_sequence(answer) == [1, 2, 3]
    assert meta["question_coverage"]["numbering_matches"] is True
    assert meta["question_coverage_repaired"] is True
    assert len(calls) == 2


def test_peer_review_uses_other_configured_provider(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("ARLAW_MULTI_MODEL_REVIEW", "true")
    monkeypatch.setattr(llm, "PROVIDERS", {"groq": lambda payload: ("Primary answer.", "primary-model")})
    answer, error, meta = llm.generate([{"role": "user", "content": "Explain legal precedent"}])
    assert error is None
    assert "Independent model review" not in answer
    assert meta["review_enabled"] is False


def test_invalid_task_route_falls_back_to_default(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "groq,ollama")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    monkeypatch.setenv("ARLAW_ROUTE_LEGAL_RESEARCH", "not-a-provider")
    assert llm.provider_order("legal_research") == []


def test_professional_task_classification():
    assert llm.classify_task("Help me prepare a legal memo for my client") == "lawyer_assistance"
    assert llm.classify_task("Prepare a bank reconciliation and trial balance") == "accounting"
    assert llm.classify_task("Calculate my GST return and income tax filing") == "ca_tax"
    assert llm.classify_task("Create a neutral evidence matrix for judicial research") == "judicial_research"


def test_chat_message_schema_limits_content():
    from app.main import ChatMessage
    import pytest
    assert ChatMessage(role="user", content="hello").content == "hello"
    with pytest.raises(Exception):
        ChatMessage(role="user", content="")



def test_repetition_report_detects_repeated_sections():
    repeated = "Section 54 has a unique rule in the source document.\n\n" * 4
    result = llm.repetition_report(repeated)
    assert result["is_repetitive"] is True
    assert result["repeated_blocks"] == 1


def test_generate_attempts_repair_for_repeated_sections(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    repeated = "Section 54 has a repeated generic description that is long enough to flag.\n\n" * 4
    corrected = "Section 54: verified provision A.\n\nSection 55: verified provision B.\n\nSection 56: verified provision C."
    def fake_provider(payload):
        calls.append(payload)
        return (repeated, "test-model") if len(calls) == 1 else (corrected, "test-model")
    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate([{"role": "user", "content": "List sections 54 to 56"}])
    assert error is None
    assert answer == corrected
    assert meta["repetition_repaired"] is True
    assert len(calls) == 2


def test_generate_continues_only_on_length_finish_reason(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    calls = []
    def fake_provider(payload):
        calls.append(payload)
        if len(calls) == 1:
            return ("Beginning of answer.", "test-model", "length")
        return ("Completed ending.", "test-model", "stop")
    monkeypatch.setattr(llm, "PROVIDERS", {"groq": fake_provider})
    answer, error, meta = llm.generate([{"role": "user", "content": "Explain a legal topic"}])
    assert error is None
    assert "Beginning of answer." in answer and "Completed ending." in answer
    assert meta["continuations"] == 1
    assert meta["incomplete"] is False


def test_repetition_warning_survives_failed_repair(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    repeated = "A repeated legal section description that should trigger the warning.\n\n" * 4
    monkeypatch.setattr(llm, "PROVIDERS", {"groq": lambda payload: (repeated, "test-model")})
    answer, error, meta = llm.generate([{"role": "user", "content": "List legal sections"}])
    assert error is None
    assert meta["quality"]["is_repetitive"] is True
    assert "quality_warning" in meta


def test_messages_budget_long_history():
    messages = [{"role": "user", "content": "x" * 5000} for _ in range(30)]
    payload = llm._messages(messages, context="c" * 20000, task="general")
    assert len(payload) <= 14
    assert sum(len(str(x.get("content", ""))) for x in payload) < 24000
    assert payload[-1]["role"] == "user"


def test_retry_delay_parses_groq_body():
    class Response:
        headers = {}
        text = '{"error":{"message":"Please try again in 27.9075s."}}'
    assert 27 < llm._retry_delay(Response()) < 30


def test_retry_delay_parses_retry_after_header():
    class Response:
        headers = {"retry-after": "3"}
        text = ""
    assert 3 <= llm._retry_delay(Response()) <= 4


def test_citation_validation_accepts_bold_labels_and_does_not_claim_verification():
    result = llm.validate_citations("See **S1** and [S2]; **S9** is unknown.", ["S1", "S2"])
    assert result["cited"] == ["S1", "S2", "S9"]
    assert result["valid"] == ["S1", "S2"]
    assert result["invalid"] == ["S9"]
    assert result["status"] == "invalid_reference"
    assert "not verified" in result["scope"]


def test_provider_failure_details_are_safe_and_specific():
    import requests

    assert llm._provider_failure_detail(
        "groq", RuntimeError("GROQ_API_KEY is not configured")
    ) == "groq: API key not configured"

    assert llm._provider_failure_detail(
        "ollama", RuntimeError("Ollama returned an empty response")
    ) == "ollama: empty response"

    assert llm._provider_failure_detail(
        "groq", requests.Timeout()
    ) == "groq: timeout"

    assert llm._provider_failure_detail(
        "ollama", requests.ConnectionError()
    ) == "ollama: connection error"


def test_provider_failure_details_do_not_expose_unknown_error_text():
    secret_like_text = "private-token-example"
    result = llm._provider_failure_detail(
        "groq", RuntimeError(secret_like_text)
    )
    assert result == "groq: RuntimeError"
    assert secret_like_text not in result


def test_citation_coverage_detects_uncited_prose_paragraphs():
    answer = (
        "## Overview\n\n"
        "The rule applies to all persons within the territory. [S1]\n\n"
        "A second legal proposition is presented here without a citation."
    )
    result = llm.validate_citations(answer, ["S1"])
    assert result["paragraphs_checked"] == 2
    assert result["paragraphs_with_citations"] == 1
    assert result["uncited_paragraphs"] == 1
    assert result["coverage_status"] == "uncited_paragraphs_detected"
    assert "does not verify" in result["scope"]


def test_citation_coverage_does_not_claim_source_support():
    answer = (
        "This paragraph includes a citation label. [S1]\n\n"
        "Another paragraph also includes a citation label. **S1**"
    )
    result = llm.validate_citations(answer, ["S1"])
    assert result["paragraphs_checked"] == 2
    assert result["paragraphs_with_citations"] == 2
    assert result["uncited_paragraphs"] == 0
    assert result["coverage_status"] == "citation_labels_present_in_checked_paragraphs"
    assert result["status"] == "reference_exists_not_verified"


def test_citation_coverage_reports_missing_retrieved_sources():
    answer = "This paragraph contains a legal statement but no source label."
    result = llm.validate_citations(answer, [])
    assert result["coverage_status"] == "no_retrieved_sources"
    assert result["uncited_paragraphs"] == 1


def test_citation_coverage_checks_table_rows_and_prose():
    answer = (
        "# Heading\n\n"
        "| Topic | Explanation |\n"
        "|---|---|\n"
        "| Rule | A table entry without a citation |\n\n"
        "This prose paragraph contains a citation. [S1]"
    )
    result = llm.validate_citations(answer, ["S1"])
    assert result["paragraphs_checked"] == 2
    assert result["paragraphs_with_citations"] == 1
    assert result["uncited_paragraphs"] == 1
    assert result["units_by_type"]["table_row"] == 1
    assert result["units_by_type"]["paragraph"] == 1


def test_citation_coverage_checks_each_list_item():
    answer = (
        "- This legal proposition has a source. [S1]\n"
        "- This second legal proposition is missing a source."
    )
    result = llm.validate_citations(answer, ["S1"])
    assert result["paragraphs_checked"] == 2
    assert result["paragraphs_with_citations"] == 1
    assert result["uncited_paragraphs"] == 1
    assert result["units_by_type"]["list_item"] == 2


def test_constitutional_questions_are_legal_research():
    import app.llm as llm

    assert llm.classify_task(
        "Do Article 14 protections apply to all persons?"
    ) == "legal_research"
    assert llm.classify_task(
        "Explain constitutional rights"
    ) == "legal_research"
    assert llm.classify_task(
        "What does the Constitution say about equality?"
    ) == "legal_research"

def test_bengali_and_hindi_legal_keywords():
    import app.llm as llm

    assert llm.classify_task("\u0986\u0987\u09a8") == "legal_research"
    assert llm.classify_task("\u0915\u093e\u0928\u0942\u0928") == "legal_research"

def test_ordinary_article_writing_is_not_legal_research():
    import app.llm as llm

    assert llm.classify_task(
        "Write an article about climate change"
    ) == "general"
    assert llm.classify_task(
        "Write articles about science"
    ) == "general"
    assert llm.classify_task(
        "Do Article 14 protections apply to all persons?"
    ) == "legal_research"

def test_negative_legal_topic_instructions_do_not_trigger_legal_research():
    assert llm.classify_task(
        "Write a short educational article about climate change. "
        "Do not discuss laws or legal regulations."
    ) == "general"
    assert llm.classify_task(
        "Explain climate change without discussing legal regulations."
    ) == "general"


def test_positive_legal_intent_survives_unrelated_negative_instruction():
    assert llm.classify_task(
        "Explain Article 14 of the Constitution. "
        "Do not discuss unrelated laws."
    ) == "legal_research"
    assert llm.classify_task(
        "Explain constitutional rights. Do not discuss unrelated laws."
    ) == "legal_research"


def test_groq_gpt_oss_requests_final_answer_without_reasoning(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "openai/gpt-oss-20b")

    captured = {}

    class FakeResponse:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [{
                    "message": {"content": "Final answer"},
                    "finish_reason": "stop"
                }]
            }

    def fake_post(url, headers, json, timeout):
        captured["url"] = url
        captured["json"] = json
        return FakeResponse()

    monkeypatch.setattr(llm.requests, "post", fake_post)

    answer, model, finish_reason = llm._groq([
        {"role": "user", "content": "Explain Article 14"}
    ])

    assert answer == "Final answer"
    assert model == "openai/gpt-oss-20b"
    assert finish_reason == "stop"
    assert captured["json"]["include_reasoning"] is False
    assert captured["json"]["reasoning_effort"] == "low"


def test_groq_non_gpt_oss_does_not_receive_gpt_oss_parameters(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    captured = {}

    class FakeResponse:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [{
                    "message": {"content": "Test answer"},
                    "finish_reason": "stop"
                }]
            }

    def fake_post(url, headers, json, timeout):
        captured["json"] = json
        return FakeResponse()

    monkeypatch.setattr(llm.requests, "post", fake_post)

    answer, model, finish_reason = llm._groq([
        {"role": "user", "content": "Test"}
    ])

    assert answer == "Test answer"
    assert "include_reasoning" not in captured["json"]
    assert "reasoning_effort" not in captured["json"]


def test_provider_order_enables_gemini_only_when_key_is_configured(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "groq-test")
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-test")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "groq,gemini,ollama")
    assert llm.provider_order() == ["groq", "gemini"]

    monkeypatch.delenv("GEMINI_API_KEY")
    assert llm.provider_order() == ["groq"]


def test_gemini_adapter_maps_messages_and_response(monkeypatch):
    from types import SimpleNamespace

    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return SimpleNamespace(
            status_code=200,
            raise_for_status=lambda: None,
            json=lambda: {
                "candidates": [{
                    "content": {
                        "parts": [{"text": "Gemini test answer"}]
                    },
                    "finishReason": "STOP",
                }]
            },
        )

    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    monkeypatch.setattr(llm.requests, "post", fake_post)

    answer, model, finish = llm._gemini([
        {"role": "system", "content": "Follow the system rules."},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Previous answer"},
        {"role": "user", "content": "Continue"},
    ])

    assert answer == "Gemini test answer"
    assert model == "gemini-test-model"
    assert finish == "stop"
    assert captured["url"].endswith(
        "/models/gemini-test-model:generateContent"
    )
    assert captured["headers"]["x-goog-api-key"] == "test-gemini-key"
    body = captured["json"]
    assert body["systemInstruction"]["parts"][0]["text"] == "Follow the system rules."
    assert [item["role"] for item in body["contents"]] == [
        "user", "model", "user"
    ]


def test_generate_falls_back_from_groq_to_gemini(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "groq-test")
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-test")
    monkeypatch.setenv("OLLAMA_ENABLED", "false")
    monkeypatch.setenv("ARLAW_PROVIDER_ORDER", "groq,gemini")
    monkeypatch.setenv("ARLAW_MULTI_MODEL_REVIEW", "false")

    calls = []

    def groq_failure(payload):
        calls.append("groq")
        raise RuntimeError("HTTP 429")

    def gemini_success(payload):
        calls.append("gemini")
        return "Fallback answer", "gemini-test-model", "stop"

    monkeypatch.setattr(llm, "PROVIDERS", {
        "groq": groq_failure,
        "gemini": gemini_success,
    })

    answer, error, meta = llm.generate([
        {"role": "user", "content": "Explain a legal concept"}
    ])

    assert error is None
    assert answer
    assert calls == ["groq", "gemini"]
    assert meta["provider"] == "gemini"


def test_groq_does_not_wait_for_long_429_reset_before_fallback(monkeypatch):
    import requests

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("ARLAW_GROQ_429_RETRY_MAX_SECONDS", "2")
    calls = []
    slept = []

    class RateLimited:
        status_code = 429
        headers = {"retry-after": "27"}
        text = "rate limit"

        def raise_for_status(self):
            raise requests.HTTPError(response=self)

    def fake_post(*args, **kwargs):
        calls.append(kwargs["timeout"])
        return RateLimited()

    monkeypatch.setattr(llm.requests, "post", fake_post)
    monkeypatch.setattr(llm.time, "sleep", lambda seconds: slept.append(seconds))

    import pytest
    with pytest.raises(requests.HTTPError):
        llm._groq([{"role": "user", "content": "test"}])

    assert len(calls) == 1
    assert slept == []
    assert isinstance(calls[0], tuple)
    assert calls[0][0] == 10


def test_gemini_uses_separate_connect_and_read_timeouts(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    captured = {}

    def fake_post(url, **kwargs):
        captured.update(kwargs)
        return SimpleNamespace(
            status_code=200,
            raise_for_status=lambda: None,
            json=lambda: {"candidates": [{
                "content": {"parts": [{"text": "ok"}]},
                "finishReason": "STOP",
            }]},
        )

    monkeypatch.setattr(llm.requests, "post", fake_post)
    answer, model, finish = llm._gemini([{"role": "user", "content": "test"}])

    assert answer == "ok"
    assert captured["timeout"] == (10, 150)


def test_gemini_retries_one_transient_503(monkeypatch):
    import requests

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("ARLAW_GEMINI_503_RETRY_MAX_SECONDS", "3")
    calls, sleeps = [], []

    class Response:
        def __init__(self, status, data):
            self.status_code = status
            self.headers = {}
            self.text = "temporary overload"
            self._data = data

        def json(self):
            return self._data

        def raise_for_status(self):
            if self.status_code >= 400:
                raise requests.HTTPError(response=self)

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        if len(calls) == 1:
            return Response(503, {"error": {"status": "UNAVAILABLE"}})
        return Response(200, {"candidates": [{
            "content": {"parts": [{"text": "recovered"}]},
            "finishReason": "STOP",
        }]})

    monkeypatch.setattr(llm.requests, "post", fake_post)
    monkeypatch.setattr(llm.time, "sleep", lambda seconds: sleeps.append(seconds))
    answer, model, finish = llm._gemini([{"role": "user", "content": "test"}])

    assert answer == "recovered"
    assert finish == "stop"
    assert len(calls) == 2
    assert sleeps == [2.0]



def test_generate_uses_aggregate_routed_task_from_context(monkeypatch):
    calls = []

    monkeypatch.setattr(llm, "provider_order", lambda task=None: calls.append(task) or ["fake"])
    captured = {}
    def fake_generate_complete(name, payload):
        captured["payload"] = payload
        return {
            "provider": name, "model": "test-model", "answer": "Economics answer.",
            "continuations": 0, "incomplete": False,
        }
    monkeypatch.setattr(llm, "_generate_complete", fake_generate_complete)

    answer, error, meta = llm.generate(
        [{"role": "user", "content": "1. Define ceteris paribus.\n2. Explain Giffen goods."}],
        "ARLAW_ROUTED_TASK=economics\n[S1] Economics source excerpt.",
        ["S1"],
    )

    assert error is None
    assert answer == "Economics answer."
    assert calls == ["economics"]
    assert meta["task"] == "economics"
    prompt_text = "\\n".join(item["content"] for item in captured["payload"])
    assert "SPECIALIST MODE: Economics." in prompt_text
    assert "ARLAW_ROUTED_TASK=" not in prompt_text


def test_generate_ignores_invalid_routed_task_and_classifies_question(monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "provider_order", lambda task=None: calls.append(task) or ["fake"])
    monkeypatch.setattr(
        llm, "_generate_complete",
        lambda name, payload: {
            "provider": name, "model": "test-model", "answer": "Answer.",
            "continuations": 0, "incomplete": False,
        },
    )

    _, error, meta = llm.generate(
        [{"role": "user", "content": "Explain diminishing marginal utility."}],
        "ARLAW_ROUTED_TASK=not_a_real_specialist\n[S1] Source.",
        ["S1"],
    )

    assert error is None
    assert calls == ["economics"]
    assert meta["task"] == "economics"
