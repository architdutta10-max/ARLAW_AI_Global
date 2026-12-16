from app import knowledge


def test_reported_pdf_failures_retrieve_topic_matched_sources(monkeypatch, tmp_path):
    monkeypatch.setattr(knowledge, "DB_PATH", tmp_path / "pdf-coverage.db")
    knowledge.init_db()
    knowledge.seed_builtin_knowledge()

    cases = [
        (
            "What did C.O. 272 do, and how was it distinct from C.O. 273?",
            "IN", "legal_research", "Article 370 and Supreme Court judgment",
        ),
        (
            "Which 2019 Act reorganized Jammu and Kashmir, and when did it take effect?",
            "IN", "legal_research", "Jammu and Kashmir Reorganisation Act, 2019",
        ),
        (
            "What information should a reliable legal citation provide?",
            "IN", "legal_research", "legal citation and pinpoint",
        ),
        (
            "What is a public good, and what two characteristics define it?",
            "IN", "economics", "Public goods: non-rivalry and non-excludability",
        ),
        (
            "What is sustainable development?",
            "IN", "economics", "sustainable development and intergenerational needs",
        ),
        (
            "What is the separation of powers, and why is it used?",
            "IN", "general", "Separation of powers, constitutional institutions",
        ),
        (
            "What is the difference between a treaty and a domestic statute?",
            "IN", "legal_research", "Treaty implementation and domestic law",
        ),
        (
            "A user asks whether a new law is in force today. What should an AI verify?",
            "IN", "legal_research", "Checking current legislation and commencement",
        ),
        (
            "What is the difference between correlation and causation?",
            "IN", "economics", "Evidence, sources, citations and uncertainty",
        ),
        (
            "A source gives a statistic but no date or method. What limitations matter?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
        (
            "How should an AI handle a question whose answer depends on the country or state?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
        (
            "Why include the publication date when discussing fast-changing law or policy?",
            "IN", "legal_research", "Checking current legislation and commencement",
        ),
        (
            "What should an AI do when trustworthy sources disagree on an interpretation?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
        (
            "How can a response distinguish verified facts from analysis?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
        (
            "Why are many citations not automatically accurate?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
        (
            "What is the difference between citation coverage and citation precision?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
        (
            "What should an AI say about a prediction that cannot be known with certainty?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
        (
            "A user asks for the current minimum wage but gives no location. What clarification is needed?",
            "IN", "economics", "Evidence, sources, citations and uncertainty",
        ),
        (
            "What is a confidence interval, in plain language?",
            "IN", "economics", "Confidence intervals and interval estimation (NIST)",
        ),
        (
            "What is one practical way to check whether citations support the claims?",
            "IN", "general", "Evidence, sources, citations and uncertainty",
        ),
    ]

    for query, jurisdiction, task, expected_title in cases:
        results = knowledge.search(query, 6, jurisdiction, task)
        assert results, query
        assert any(expected_title.lower() in item["title"].lower() for item in results), (
            query, [item["title"] for item in results]
        )
