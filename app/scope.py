"""Strict professional-purpose gate for ARLAW AI Global."""
from __future__ import annotations
import re

SCOPE_REFUSAL = (
    "I am ARLAW AI Global, a research assistant for law, economics, politics, governance, "
    "international affairs and related professional workflows. This request appears outside "
    "that scope."
)

_PATTERNS = {
    "legal_research": r"\b(legal|legislation|statute|labour\s+code|labor\s+code|acts?\s+(?:of\s+)?(?:18|19|20)\d{2}|(?:18|19|20)\d{2}\s+act\b|regulation|constitution|constitutional|"
                      r"contract|tort|crime|criminal|civil|rights?|liability|amendments?|103(?:rd)?\s+(?:constitutional\s+)?amendment|economically weaker sections|EWS|EWS quota|affirmative action|reservation policy|reservation system|compliance|"
                      r"jurisdiction|court|case law|judg(?:e)?ment|precedent|litigation|article\s+\d+|section\s+\d+|"
                      r"fundamental rights|life and personal liberty|equality before the law|equal protection of the laws|judicial review|"
                      r"arbitration|legal notice|petition|plaint|bail|evidence|procedure|treaty|C\.?\s*O\.?\s*272|C\.?\s*O\.?\s*273|Jammu\s+and\s+Kashmir\s+Reorganisation\s+Act|law\s+in\s+force|current\s+law|good\s+law)\b",
    "economics": r"\b(econom(?:y|ic|ics|ist)|microeconomics|macroeconomics|price ceilings?|maximum price|price controls?|price floors?|wage floors?|minimum wage|diminishing marginal utility|marginal utility|additional satisfaction|law of variable proportions|marginal product|total product|consumer surplus|producer surplus|law of demand|law of supply|ceteris paribus|other things remaining equal|other things being equal|all else equal|inflation|gdp|fiscal|monetary|rbi|central bank|"
                 r"public finance|market structure|competition policy|trade policy|"
                 r"employment|labour market|unemployment|poverty|inequality|budget|"
                 r"interest rate|exchange rate|economic policy|trade union|trade unions|"
                 r"union trade|international trade|domestic trade|foreign trade|"
                 r"balance of trade|balance of payments|imports?|exports?|tariffs?|"
                 r"commerce|commercial activity|supply chain|supply chains|"
                 r"microeconomics|macroeconomics|economic growth|economic development|"
                 r"national income|per capita income|purchasing power|"
                 r"banking|bank account|commercial bank|investment banking|"
                 r"capital market|money market|stock market|share market|"
                 r"statistics for economics|economic statistics|complete enumeration|census|"
                 r"central tendency|extreme values|ordered dataset|middle value|median|mode|"
                 r"karl pearson|coefficient of correlation|linear correlation|index number|base year|reference year|"
                 r"industrial policy resolution|lpg reforms|planning commission|niti aayog|"
                 r"informal sector|unorganised sector|unorganized sector|job security|social benefits|"
                 r"surplus labor|surplus labour|giffen goods?|veblen goods?|inferior goods?|income effect|substitution effect|"
                 r"present needs|future generations|status or prestige|status consumption|conspicuous consumption|"
                 r"securities market|financial market|financial markets|"
                 r"financial system|financial services|financial planning|"
                 r"corporate finance|personal finance|public finance|"
                 r"financial management|financial literacy|financial inclusion|"
                 r"investment|investments|investor|investors|portfolio|"
                 r"mutual funds?|equities|equity|bonds?|debentures|"
                 r"shares|stocks|dividends?|derivatives|commodities|"
                 r"credit|loans?|lending|borrowing|debt|interest|"
                 r"insurance|pension|retirement planning|risk management|"
                 r"accounting|bookkeeping|auditing|audit|taxation|tax planning|"
                 r"income tax|gst|goods and services tax|corporate tax|"
                 r"revenue|profit|loss|cash flow|cashflows|assets|liabilities|"
                 r"balance sheet|profit and loss|financial statements|"
                 r"working capital|capital budgeting|cost accounting|"
                 r"monetary policy|fiscal policy|repo rate|reverse repo|"
                 r"foreign exchange|forex|currency exchange|exchange rate|"
                 r"labour economics|labor economics|industrial relations|"
                 r"collective bargaining|wages?|minimum wage|trade barriers|"
                 r"free trade|protectionism|globalisation|globalization|law of demand|law of supply|demand|supply|duopoly|monopoly|oligopoly|monopolistic competition|perfect competition|imperfect competition|market equilibrium|market failure|market power|price elasticity|income elasticity|cross elasticity|elasticity|scarcity|opportunity cost|production possibility frontier|production possibility curve|factors of production|consumer behaviour|consumer behavior|producer behaviour|producer behavior|marginal utility|marginal cost|marginal revenue|average cost|fixed cost|variable cost|total cost|total revenue|economies of scale|diseconomies of scale|cost of production|means of production|economic rent|externality|externalities|sustainable development|public good|public goods|correlation|causation|causal inference|confidence interval|statistical estimate|statistics)\b",
    "governance": r"\b(governance|public policy|public administration|government|"
                  r"regulator|regulatory|institution|transparency|accountability|"
                  r"public procurement|welfare policy|administrative reform|reservation policy|reservation system|affirmative action|social justice|economically weaker sections|EWS quota)\b",
    "politics": r"\b(politics|political|politician|politicians|political science|political economy|election|elections|electoral|vote|voting|voter|voters|ballot|political party|political parties|party system|campaign|campaigns|legislature|parliament|parliamentary|president|prime minister|head of state|government formation|coalition government|political ideology|ideologies|liberalism|conservatism|socialism|communism|fascism|libertarianism|nationalism|populism|democracy|authoritarianism|federalism|separation of powers|public opinion|constituency|referendum|political institution|political institutions|foreign policy)\b",
    "international_affairs": r"\b(international|international relations|international affairs|geopolitics|foreign policy|foreign affairs|diplomacy|diplomatic|bilateral|multilateral|united nations|security council|nato|european union|asean|g[78]|g20|treaty|armed conflict|civil war|war|ceasefire|peace process|territorial dispute|border dispute|sanctions|global governance|sovereignty|international organization|international organisation|relations between (?:countries|states)|country relations)\b|\b[A-Z][\w.-]*\s*[-–]\s*[A-Z][\w.-]*\s+relations\b",
    "professional": r"\b(accounting|bookkeeping|audit|tax|gst|income tax|tds|"
                    r"financial statement|balance sheet|due diligence|risk assessment|"
                    r"document review|contract review|legal drafting|case management|"
                    r"compliance workflow|forensic accounting)\b",
    "comparative": r"\b(comparative|cross.border|international law|international trade|"
                   r"treaty|convention|sanctions|foreign jurisdiction)\b",
    # Evidence, source quality, uncertainty and citation questions are core
    # research skills for the supported fields, even without a topic label.
    "research_methods": r"\b(?:primary source|official source|authoritative source|trustworthy sources?|sources? disagree|source discrepancy|citation(?:s| coverage| precision)?|cite|cited|verify (?:a |the )?(?:claim|citation|source|answer)|support (?:a |the )?(?:claim|answer)|verified facts?|analysis|false premise|prediction|forecast|confidence interval|correlation|causation|statistic(?:s|al)?|publication date|relevant date|jurisdiction (?:involved|applies|applied)|country or state involved|law in force|current law|new law|good law|current officeholder)\b",
}
_COMPILED = {k: re.compile(v, re.I) for k, v in _PATTERNS.items()}

_ECONOMICS_LAW_RE = re.compile(r"\b(?:law of (?:demand|supply|diminishing marginal utility|variable proportions))\b", re.I)

# Recognise criminal-law questions expressed as factual scenarios rather
# than explicit legal terminology. Keep ordinary property-related questions
# outside scope unless an offence indicator is also present.
_CRIMINAL_OFFENCE_RE = re.compile(
    r"\b(?:theft|stealing|stolen|robbery|robbery|extortion|murder|"
    r"assault|kidnapping|snatching|cheating|forgery|bribery|trespass|"
    r"criminal intimidation|criminal breach of trust)\b",
    re.I,
)
_DISHONEST_TAKING_RE = re.compile(
    r"\bdishonest(?:ly)?\b[^.!?]{0,160}\b"
    r"(?:take|takes|took|taking|steal|steals|stole|stealing|"
    r"remove|removes|removed)\b",
    re.I,
)
_UNCONSENTED_TAKING_RE = re.compile(
    r"\b(?:take|takes|took|taking|steal|steals|stole|stealing|"
    r"remove|removes|removed)\b[^.!?]{0,160}\b"
    r"(?:without\s+(?:their\s+|the\s+)?consent|without\s+permission)\b",
    re.I,
)
_PROPERTY_RE = re.compile(
    r"\b(?:property|phone|mobile|wallet|money|vehicle|car|goods|"
    r"belongings|laptop|jewell?ery|bag|bicycle|bike|item)\b",
    re.I,
)

def is_criminal_law_query(text: str) -> bool:
    """Recognise named offences and clear criminal fact patterns."""
    value = str(text or "")
    if _CRIMINAL_OFFENCE_RE.search(value):
        return True
    taking = (
        _DISHONEST_TAKING_RE.search(value)
        or _UNCONSENTED_TAKING_RE.search(value)
    )
    return bool(taking and _PROPERTY_RE.search(value))

_FOLLOW_UP = re.compile(
    r"^\s*(?:and|also|why|how|what about|explain|elaborate|continue|"
    r"give examples|more details|summarize|summarise|in simple words|"
    r"what does that mean|please explain)\b", re.I
)

def assess_scope(question: str, messages=None) -> dict:
    """Allow only designated professional subject matter; inherit clear follow-ups."""
    text = str(question or "").strip()
    matched = [name for name, pattern in _COMPILED.items() if pattern.search(text)]
    # Economics concepts such as "legal maximum price" describe market
    # interventions, not legal research. Strip this narrowly-defined false hit.
    economics_price_control = re.search(
        r"\blegal\s+(?:maximum\s+price|price\s+ceiling|minimum\s+wage|wage\s+floor)\b",
        text, re.I,
    )
    if economics_price_control and "economics" in matched:
        matched = [name for name in matched if name != "legal_research"]
    if re.search(r"\blaw\s+of\s+(?!demand\b|supply\b|diminishing\s+marginal\s+utility\b|variable\s+proportions\b)[a-z]", text, re.I):
        if "legal_research" not in matched:
            matched.append("legal_research")
    if is_criminal_law_query(text) and "legal_research" not in matched:
        matched.append("legal_research")
    if matched:
        return {"in_scope": True, "categories": matched, "inherited": False}
    if messages and _FOLLOW_UP.search(text):
        for item in reversed(list(messages)[:-1]):
            if item.get("role") == "user":
                prior = str(item.get("content", ""))
                prior_matches = [name for name, pattern in _COMPILED.items() if pattern.search(prior)]
                if prior_matches:
                    return {"in_scope": True, "categories": prior_matches, "inherited": True}
                break
    return {"in_scope": False, "categories": [], "inherited": False}
