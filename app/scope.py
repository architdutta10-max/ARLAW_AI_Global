"""Strict professional-purpose gate for ARLAW AI Global."""
from __future__ import annotations
import re

SCOPE_REFUSAL = (
    "I am ARLAW AI, a legal assistant for questions about law, criminal justice, "
    "economics, governance and related matters in any country. This request appears to be outside that scope. "
    "If it has a legal side, please tell me which law or situation you mean."
)

_PATTERNS = {
    "legal_research": r"\b(legal|legislation|statute|labour\s+code|labor\s+code|acts?\s+(?:of\s+)?(?:18|19|20)\d{2}|(?:18|19|20)\d{2}\s+act\b|regulation|constitution|constitutional|"
                      r"contract|tort|crime|criminal|civil|rights?|liability|amendments?|103(?:rd)?\s+(?:constitutional\s+)?amendment|economically weaker sections|EWS|EWS quota|affirmative action|reservation policy|reservation system|compliance|"
                      r"jurisdiction|court|case law|judg(?:e)?ment|precedent|litigation|article\s+\d+|section\s+\d+|"
                      r"fundamental rights|life and personal liberty|equality before the law|equal protection of the laws|judicial review|"
                      r"arbitration|legal notice|petition|plaint|bail|evidence|procedure|treaty|C\.?\s*O\.?\s*272|C\.?\s*O\.?\s*273|Jammu\s+and\s+Kashmir\s+Reorganisation\s+Act|law\s+in\s+force|current\s+law|good\s+law)\b",
    "economics": r"\b(buyers?|sellers?|consumers?|producers?|econom(?:y|ic|ics|ist)|microeconomics|macroeconomics|price ceilings?|maximum price|price controls?|price floors?|wage floors?|minimum wage|diminishing marginal utility|marginal utility|additional satisfaction|law of variable proportions|marginal product|total product|consumer surplus|producer surplus|law of demand|law of supply|ceteris paribus|other things remaining equal|other things being equal|all else equal|inflation|gdp|fiscal|monetary|rbi|central bank|"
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
_PATTERNS["everyday_law"] = (
    r"\b(landlords?|tenants?|tenancy|evict(?:ed|ion)?|rent agreement|security deposit|"
    r"employer|employee|fired|dismiss(?:ed|al)|terminat(?:ed|ion)|resign(?:ation)?|notice period|gratuity|"
    r"divorce|alimony|maintenance|custody|dowry|marriage|domestic violence|harass(?:ed|ment)|"
    r"inherit(?:ance|ed)?|will and testament|succession|partition|property dispute|encroach(?:ment|ed)?|"
    r"sale deed|registry|mutation|stamp duty|"
    r"police|arrest(?:ed)?|fir|bail|chargesheet|summons|warrant|"
    r"cheat(?:ed|ing)|fraud|scam|defam(?:ation|ed)|threat(?:ened|s)?|stalk(?:ing|ed)|"
    r"consumer complaint|refund|defective|warranty|cheque bounce|dishonou?red cheque|"
    r"copyright|trademark|patent|intellectual property|"
    r"visa|immigration|citizenship|passport|deport(?:ed|ation)?|asylum|"
    r"sue|suing|lawsuit|lawyer|attorney|advocate|solicitor|barrister|legal advice|legal notice|"
    r"rti|right to information|data privacy|gdpr|"
    r"accident claim|insurance claim|compensation|negligence|medical negligence|"
    r"traffic (?:fine|challan)|drunk driving|speeding ticket|"
    r"company registration|incorporat(?:e|ion)|shareholders?|partnership deed|llp|startup compliance|"
    r"is it (?:legal|illegal)|is it a crime|can i be (?:sued|arrested|punished)|what are my rights)\b"
)
_PATTERNS["criminal_justice"] = (
    r"\b(criminology|criminologist|victimology|penology|criminal justice|polic(?:e|ing)|prisons?|prisoners?|"
    r"incarceration|imprisonment|parole|probation|remission|sentenc(?:ing|ed)|(?:theories of )?punishment|death penalty|"
    r"capital punishment|plea bargain(?:ing)?|acquit(?:tal|ted)|convict(?:ion|ed)|prosecut(?:or|ion|ed)|defendant|"
    r"accused|offenders?|offences?|offenses?|reoffend\w*|recidivism|juvenile justice|juvenile delinquency|"
    r"restorative justice|forensics?|chain of custody|cyber ?crime|organi[sz]ed crime|white[- ]collar crime|"
    r"victims?|hacked|identity theft|(?:hit|beat|beats|beating|attacked) me)\b"
)
_PATTERNS["disability_education_rights"] = (
    r"\b(autis(?:m|tic)|disabilit(?:y|ies)|disabled|divyang(?:jan)?|pwd|pwbd|udid|rpwd|dyslexi[ac]|"
    r"special needs|neurodivergen(?:t|ce)|reasonable accommodation|compensatory time|extra time in (?:the )?exam|"
    r"admissions?|reservation quota|seat quota|scholarships?|fee waiver|jee|josaa|iit)\b"
)
_CARE_FOLLOW_UP = re.compile(r"\b(?:he|him|his|she|her|my (?:son|daughter|child))\b", re.I)
_PATTERNS["rights"] = r"\b(legal research|research engine|jurist|tribunal|icj|icc|wto|common law|civil law|customary law|geneva|bns|ipc|preamble|judiciary exam|judicial services|clat|upsc|which article|human rights|fundamental (?:rights|dut(?:y|ies)|laws?)|right to \w+|freedom (?:of|to)|type of education|declaration of|convention|covenant)\b"
_PATTERNS["harm_or_death"] = (
    r"\b(murd[a-z]*|(?:got|gets|was|were|been|is) (?:killed|stabbed|shot|poisoned|injured|beaten)|food[- ]?poison[a-z]*|"
    r"(?:died|death) (?:due to|because of|from|in|at|after)|(?:anyone|anybody|someone|somebody|child|student|person) "
    r"(?:has |have )?(?:died|dies|killed))\b"
)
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
    r"^\s*(?:and|also|why|how|what about|explain|elaborate|continue|next|"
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
    # Criminal-justice topics use the source-grounded legal pipeline.
    if "criminal_justice" in matched and "legal_research" not in matched:
        matched.append("legal_research")
    if "disability_education_rights" in matched and "legal_research" not in matched:
        matched.append("legal_research")
    if "rights" in matched and "legal_research" not in matched:
        matched.append("legal_research")
    if "harm_or_death" in matched and "legal_research" not in matched:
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
    # A follow-up about the same child stays in the disability-rights conversation.
    if messages and _CARE_FOLLOW_UP.search(text):
        for item in list(messages)[:-1]:
            if item.get("role") == "user" and _COMPILED["disability_education_rights"].search(str(item.get("content", ""))):
                return {"in_scope": True, "categories": ["disability_education_rights", "legal_research"], "inherited": True}
    return {"in_scope": False, "categories": [], "inherited": False}


# ---------------------------------------------------------------------------
# Science decline gate.
# ARLAW is a law, justice, economics and governance assistant. Questions about
# the natural, physical, life or earth sciences are declined. A question that
# also carries a law/justice/economics/governance anchor ("Is human cloning
# legal?", "economics of climate change") is NOT declined: it is a domain
# question that happens to mention science.
# ---------------------------------------------------------------------------
SCIENCE_REFUSAL = (
    "I am ARLAW AI, an assistant for law, justice, economics, governance and public policy. "
    "I do not answer science questions (physics, chemistry, biology, astronomy, earth science and similar). "
    "If your question has a legal, justice or economic side, such as the law on a technology, "
    "liability for a scientific harm, or the economics of a policy, tell me and I will answer that."
)

_SCIENCE_RE = re.compile(
    r"\b(?:physics|physicist|chemistry|chemist|biology|biologist|astronomy|astrophysics|cosmology|geology|"
    r"zoology|botany|microbiology|biochemistry|neuroscience|genetics?|genome|dna|rna|chromosomes?|"
    r"quantum|relativity|thermodynamics|electromagnetism|photosynthesis|mitochondria|enzymes?|proteins?|"
    r"atoms?|atomic|molecules?|molecular|electrons?|protons?|neutrons?|isotopes?|periodic table|"
    r"chemical (?:reactions?|bonds?|elements?|compounds?|equations?)|acids? and bases|"
    r"gravity|gravitation(?:al)?|black holes?|big bang|galax(?:y|ies)|solar system|planets?|stars?|"
    r"newton'?s (?:first|second|third)?\s*laws?|kinetic energy|potential energy|wavelength|photons?|"
    r"evolution|natural selection|cell division|cell membrane|ecosystems?|food chain|"
    r"tectonic|volcano(?:es)?|earthquakes?|plate tectonics|"
    r"chemical formulas?|molecular formulas?|formulas? (?:of|for) (?:water|salt|sugar|glucose|methane|ammonia)|water formula|"
    r"h2o|h\u2082o|co2|co\u2082|nacl|oxygen|hydrogen|nitrogen|carbon dioxide|sodium chloride|"
    r"boiling point|melting point|freezing point|speed of light|water cycle|sound waves?|"
    r"bacteria|viruses|organisms?|vitamins?|hormones?|"
    r"scientific method|science experiment|science project|science homework|science)\b",
    re.I,
)

# Anchors that make a question a law / justice / economics / governance question.
_DOMAIN_ANCHOR_RE = re.compile(
    r"\b(?:law|laws|legal|legally|illegal|lawful|unlawful|legislation|statute|regulation|regulated|"
    r"court|courts|judge|judgment|judgement|tribunal|crime|criminal|offence|offense|justice|rights?|"
    r"constitution(?:al)?|liability|liable|sue|lawsuit|lawyer|advocate|attorney|patent|copyright|"
    r"contract|treaty|police|prison|bail|evidence|forensic|forensics|compensation|negligence|"
    r"econom(?:y|ic|ics|ist)|gdp|inflation|tax|taxes|taxation|gst|fiscal|monetary|market|markets|trade|"
    r"price|prices|wage|wages|budget|bank|banking|finance|financial|investment|subsidy|subsidies|tariff|"
    r"policy|policies|govern(?:ment|ance)|public administration|politic(?:s|al)|election|parliament)\b",
    re.I,
)


_SCIENCE_LAW_RE = re.compile(
    r"\b(?:newton'?s\s+(?:first\s+|second\s+|third\s+)?laws?(?:\s+of\s+\w+)?|"
    r"(?:the\s+)?laws?\s+of\s+(?:physics|motion|thermodynamics|gravity|gravitation|nature|conservation|chemistry|biology))\b",
    re.I,
)


def _has_domain_anchor(value: str) -> bool:
    # "law of gravity" / "Newton's laws" use the word law in its scientific sense.
    return bool(_DOMAIN_ANCHOR_RE.search(_SCIENCE_LAW_RE.sub(" ", value)))


def is_science_query(text: str, messages=None) -> bool:
    """True for a natural/physical/life-science question with no law, justice or economics anchor.

    A short follow-up ("explain more") inherits the verdict of the previous user turn.
    """
    value = str(text or "")
    if _SCIENCE_RE.search(value):
        return not _has_domain_anchor(value)
    if messages and _FOLLOW_UP.search(value):
        for item in reversed(list(messages)[:-1]):
            if item.get("role") == "user":
                prior = str(item.get("content", ""))
                return bool(_SCIENCE_RE.search(prior)) and not _has_domain_anchor(prior)
    return False
