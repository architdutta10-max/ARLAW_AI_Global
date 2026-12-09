import pytest
import app.knowledge as knowledge


@pytest.fixture
def seeded_db(monkeypatch, tmp_path):
    monkeypatch.setattr(knowledge, "DB_PATH", tmp_path / "expanded-knowledge.db")
    knowledge.init_db()
    knowledge.seed_builtin_knowledge()
    return knowledge


@pytest.mark.parametrize("question, expected_title", [
    (
        "Explain demand supply and market equilibrium price quantity.",
        "Economics — demand, supply, equilibrium, elasticity and market structures",
    ),
    (
        "Explain price elasticity of demand and elastic inelastic unit elastic.",
        "Economics — demand, supply, equilibrium, elasticity and market structures",
    ),
    (
        "Compare perfect competition monopoly monopolistic competition and oligopoly.",
        "Economics — demand, supply, equilibrium, elasticity and market structures",
    ),
    (
        "Define opportunity cost with a practical example.",
        "Economics — scarcity, opportunity cost, utility and factors of production",
    ),
    (
        "Explain the law of diminishing marginal utility.",
        "Economics — scarcity, opportunity cost, utility and factors of production",
    ),
    (
        "What are the four factors of production land labour capital entrepreneurship?",
        "Economics — scarcity, opportunity cost, utility and factors of production",
    ),
    (
        "Differentiate microeconomics and macroeconomics.",
        "Economics — scarcity, opportunity cost, utility and factors of production",
    ),
    (
        "Explain GDP expenditure method consumption investment government exports imports.",
        "India economics — GDP, inflation, deflation, stagflation and RBI repo-rate transmission",
    ),
    (
        "Explain inflation deflation disinflation and stagflation.",
        "India economics — GDP, inflation, deflation, stagflation and RBI repo-rate transmission",
    ),
    (
        "How does an increase in RBI repo rate affect inflation borrowing and investment in India?",
        "India economics — GDP, inflation, deflation, stagflation and RBI repo-rate transmission",
    ),
])
def test_economics_questions_retrieve_topic_sources(seeded_db, question, expected_title):
    results = seeded_db.search(question, 20, "IN", "finance_tax")
    assert any(row["title"] == expected_title for row in results), (
        question, [row["title"] for row in results]
    )
    assert all(row["category"] in {"economy", "general"} for row in results)


@pytest.mark.parametrize("question", [
    "Explain Competition Act 2002 section 3 anti competitive agreements cartel price fixing.",
    "Explain Competition Act section 3(4) vertical restraints tie in exclusive supply refusal to deal.",
    "Explain section 4 abuse of dominant position and predatory pricing under Indian competition law.",
    "Does dominance alone violate section 4 of Competition Act India?",
    "Explain CCI inquiry section 19 section 26 and powers under section 27.",
    "Explain section 46 lesser penalty and lesser penalty plus for cartel disclosure.",
])
def test_competition_law_questions_retrieve_india_law(question, seeded_db):
    results = seeded_db.search(question, 20, "IN", "legal_research")
    assert results, question
    assert all(row["jurisdiction"] == "IN" for row in results)
    assert any(
        "Competition Act" in row["title"]
        for row in results
    ), [row["title"] for row in results]
    assert all(row["category"] in {"law", "general"} for row in results)


@pytest.mark.parametrize("question, expected_title", [
    (
        "What is Article 370 of India Constitution and what did Supreme Court decide in 2023?",
        "India — Constitution Article 370 and Supreme Court judgment of 2023",
    ),
    (
        "Explain Article 370 of the Indian Constitution and the 2019 Presidential Orders.",
        "India — Constitution Article 370 and Supreme Court judgment of 2023",
    ),
    (
        "Explain Jammu and Kashmir Reorganisation Act 2019 sections 3 and 4 Union territories.",
        "India — Jammu and Kashmir Reorganisation Act, 2019 official statutory framework",
    ),
])
def test_article_370_and_reorganisation_retrieve_exact_india_sources(
    seeded_db, question, expected_title
):
    results = seeded_db.search(question, 20, "IN", "legal_research")
    assert any(row["title"] == expected_title for row in results), (
        question, [row["title"] for row in results]
    )
    assert all(row["jurisdiction"] == "IN" for row in results)


def test_expanded_seed_remains_idempotent(monkeypatch, tmp_path):
    monkeypatch.setattr(knowledge, "DB_PATH", tmp_path / "idempotent-expanded.db")
    knowledge.init_db()
    first = knowledge.seed_builtin_knowledge()
    second = knowledge.seed_builtin_knowledge()
    assert first >= 15
    assert second == 0

    with knowledge.connect() as connection:
        rows = connection.execute(
            "SELECT title, COUNT(*) FROM sources "
            "WHERE file_name='bundled-curated-digest' GROUP BY title HAVING COUNT(*) > 1"
        ).fetchall()
    assert rows == []


def test_legal_fail_closed_jurisdiction_filter_is_preserved(seeded_db):
    results = seeded_db.search(
        "Article 370 Constitution Supreme Court Jammu Kashmir",
        20,
        "IN",
        "legal_research",
    )
    assert results
    assert all(row["jurisdiction"] == "IN" for row in results)
