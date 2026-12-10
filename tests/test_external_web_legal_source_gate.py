import importlib

main_module = importlib.import_module("app.main")


def test_external_web_results_do_not_bypass_legal_source_gate():
    external_results = [
        {
            "title": "Unverified search result",
            "url": "https://example.invalid/legal",
            "content": "Unverified text",
        }
    ]

    assert main_module._must_abstain_without_legal_sources(
        "legal_research",
        True,
        [],
        external_results=external_results,
    )


def test_disabled_knowledge_still_requires_legal_abstention():
    assert main_module._must_abstain_without_legal_sources(
        "legal_research", False, []
    )


def test_retrieved_legal_knowledge_sources_allow_legal_generation():
    assert not main_module._must_abstain_without_legal_sources(
        "legal_research", True, [{"title": "Jurisdiction-matched source"}]
    )


def test_general_research_is_not_blocked_by_legal_source_gate():
    assert not main_module._must_abstain_without_legal_sources(
        "general", True, []
    )