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


@pytest.mark.parametrize("question, expected_title, evidence", [
    ("Which law states that additional satisfaction falls as consumption increases?",
     "Economics ? consumer utility, diminishing marginal utility and ceteris paribus",
     "diminishing marginal utility"),
    ("What is the Latin term for other things remaining equal?",
     "Economics ? consumer utility, diminishing marginal utility and ceteris paribus",
     "ceteris paribus"),
    ("A legal maximum price set below equilibrium is called what?",
     "Economics ? price ceilings, minimum wages and the law of variable proportions",
     "price ceiling"),
    ("A legal minimum wage set above equilibrium creates what?",
     "Economics ? price ceilings, minimum wages and the law of variable proportions",
     "excess supply of labour"),
    ("In the law of variable proportions, what happens when marginal product becomes negative?",
     "Economics ? price ceilings, minimum wages and the law of variable proportions",
     "total product falls"),
    ("In which year were India's major LPG reforms introduced?",
     "Economics ? India LPG reforms and the 1991 economic policy changes",
     "introduced in 1991"),
    ("Which Industrial Policy Resolution has three schedules?",
     "Economics ? Industrial Policy Resolution 1956 and its three schedules",
     "schedule a"),
    ("Which institution replaced the Planning Commission in 2015?",
     "Economics ? Planning Commission replaced by NITI Aayog in 2015",
     "niti aayog"),
    ("Workers without job security or social benefits belong to which sector?",
     "Economics ? informal and unorganised employment in India",
     "social security"),
    ("What is development that meets present needs without compromising future generations?",
     "Economics ? sustainable development and intergenerational needs",
     "future generations"),
    ("What is complete enumeration of every unit called?",
     "Economics ? census enumeration, mean, median and Karl Pearson correlation",
     "complete enumeration"),
    ("Which measure of central tendency is most affected by extreme values?",
     "Economics ? census enumeration, mean, median and Karl Pearson correlation",
     "arithmetic mean"),
    ("What is the middle value in an ordered dataset called?",
     "Economics ? census enumeration, mean, median and Karl Pearson correlation",
     "median"),
    ("What does Karl Pearson's coefficient measure?",
     "Economics ? census enumeration, mean, median and Karl Pearson correlation",
     "linear correlation"),
    ("What is the reference year used for comparing price changes called?",
     "Economics ? base year as the reference year for price comparisons",
     "base year"),
    ("What type of demand curve does a Giffen good have?",
     "Economics ? Giffen goods, inferior goods and income and substitution effects",
     "upward"),
    ("Is a Giffen good always an inferior good?",
     "Economics ? Giffen goods, inferior goods and income and substitution effects",
     "inferior good"),
    ("Is every inferior good a Giffen good?",
     "Economics ? Giffen goods, inferior goods and income and substitution effects",
     "not every inferior good"),
    ("What explains the upward demand relationship for a Giffen good?",
     "Economics ? Giffen goods, inferior goods and income and substitution effects",
     "income effect"),
    ("Why are Veblen goods purchased?",
     "Economics ? Veblen goods, status consumption and conspicuous consumption",
     "status"),
])
def test_twenty_economics_questions_retrieve_supporting_evidence(
    seeded_db, question, expected_title, evidence
):
    results = seeded_db.search(question, 20, "IN", "finance_tax")
    matching = [row for row in results if row["title"] == expected_title]
    assert matching, (question, [row["title"] for row in results])
    assert any(
        evidence.lower() in row["content"].lower()
        for row in matching
    ), (question, evidence, [row["content"][:500] for row in matching])
    assert all(row["category"] in {"economy", "general"} for row in results)


@pytest.mark.parametrize("question", [
    "Which law states that additional satisfaction falls as consumption increases?",
    "What is ceteris paribus?",
    "What is a binding price ceiling?",
    "What happens when a minimum wage is above equilibrium?",
    "What happens when marginal product is negative?",
    "When were India's LPG reforms introduced?",
    "Explain the Industrial Policy Resolution 1956.",
    "Which institution replaced the Planning Commission?",
    "Define the informal sector.",
    "Define sustainable development.",
    "What is complete enumeration?",
    "Which average is affected by outliers?",
    "Define median.",
    "What does Karl Pearson correlation measure?",
    "What is a base year?",
    "Explain Giffen goods.",
    "Is a Giffen good an inferior good?",
    "Are all inferior goods Giffen goods?",
    "Explain the income and substitution effects in Giffen goods.",
    "What are Veblen goods?",
])
def test_twenty_economics_prompts_route_to_economics(question):
    from app.llm import classify_task
    assert classify_task(question) == "economics", (
        question, classify_task(question)
    )


def test_new_economics_sources_remain_economy_after_database_reinitialisation(seeded_db):
    seeded_db.init_db()
    seeded_db.seed_builtin_knowledge()
    titles = {
        "Economics ? consumer utility, diminishing marginal utility and ceteris paribus",
        "Economics ? price ceilings, minimum wages and the law of variable proportions",
        "Economics ? Giffen goods, inferior goods and income and substitution effects",
        "Economics ? Veblen goods, status consumption and conspicuous consumption",
        "Economics ? India LPG reforms and the 1991 economic policy changes",
        "Economics ? Industrial Policy Resolution 1956 and its three schedules",
        "Economics ? Planning Commission replaced by NITI Aayog in 2015",
        "Economics ? informal and unorganised employment in India",
        "Economics ? sustainable development and intergenerational needs",
        "Economics ? census enumeration, mean, median and Karl Pearson correlation",
        "Economics ? base year as the reference year for price comparisons",
    }
    rows = seeded_db.list_sources()
    found = {row["title"]: row["category"] for row in rows if row["title"] in titles}
    assert set(found) == titles, (titles - set(found))
    assert all(category == "economy" for category in found.values()), found
