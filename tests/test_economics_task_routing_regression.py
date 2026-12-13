from app.llm import classify_task
from app.main import _section_task, _must_abstain_without_legal_sources


def test_market_structure_question_routes_to_economics():
    q = "Differentiate perfect competition, monopoly, monopolistic competition and oligopoly."
    assert classify_task(q) == "economics"
    assert _section_task(q) == "economics"


def test_national_income_aggregates_route_to_economics():
    q = "Explain the difference between GDP, GNP, NNP and national income."
    assert classify_task(q) == "economics"
    assert _section_task(q) == "economics"


def test_gdp_measurement_routes_to_economics():
    assert classify_task("Explain GDP and its methods of measurement.") == "economics"


def test_real_and_nominal_gdp_routes_to_economics():
    assert classify_task("Differentiate nominal GDP and real GDP.") == "economics"


def test_national_income_accounting_routes_to_economics():
    assert classify_task("Explain national income accounting.") == "economics"


def test_demand_supply_and_equilibrium_route_to_economics():
    q = "Explain demand, supply and market equilibrium."
    assert classify_task(q) == "economics"
    assert _section_task(q) == "economics"


def test_price_elasticity_routes_to_economics():
    assert classify_task("Explain price elasticity of demand and its types.") == "economics"


def test_economics_does_not_trigger_legal_source_abstention():
    assert _must_abstain_without_legal_sources(
        "economics", True, []
    ) is False


def test_article_21_remains_legal_research():
    assert classify_task("Explain Article 21 of the Constitution of India.") == "legal_research"


def test_foundational_legal_question_can_be_answered_without_retrieval():
    from app.main import _must_abstain_without_legal_sources

    assert not _must_abstain_without_legal_sources(
        "legal_research", True, [], question="Which article protects life and personal liberty?"
    )
    assert _must_abstain_without_legal_sources(
        "legal_research", True, [], question="What is the current legal effect of C.O. 273?"
    )


def test_ews_amendment_remains_legal_research():
    q = "Explain the 103rd Constitutional Amendment and EWS reservation."
    assert classify_task(q) == "legal_research"


def test_competition_law_remains_legal_research():
    assert classify_task("Explain competition law and cartel regulation.") == "legal_research"


def test_mixed_economics_and_constitutional_law_remains_legal():
    q = "Explain the relationship between economics and constitutional law."
    assert classify_task(q) == "legal_research"
