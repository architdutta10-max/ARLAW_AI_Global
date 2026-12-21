"""Conservative clarification checks for underspecified legal references.

The resolver recognises high-confidence jurisdiction-specific legal references
without silently guessing where multiple instruments remain plausible.
"""
from __future__ import annotations

import re


# Common, high-confidence provisions of the Constitution of India.
# This is deliberately not a complete list of every constitutional article.
_INDIAN_CONSTITUTION_ARTICLES = {
    "14", "15", "16", "17", "19", "20", "21", "22", "23", "24",
    "25", "26", "27", "28", "29", "30", "32", "39A", "40", "44",
    "45", "48A", "51A", "72", "74", "76", "110", "123", "124",
    "136", "141", "142", "143", "148", "161", "163", "165",
    "200", "213", "214", "226", "227", "246", "249", "280",
    "300A", "311", "312", "315", "320", "323A", "324", "326",
    "352", "356", "358", "359", "360", "368", "370",
}


# Parts I to III and IV (Articles 1 to 51A) are all treated as high-confidence.
_INDIAN_CONSTITUTION_ARTICLES |= {str(n) for n in range(1, 52)} | {"2A", "21A", "31A", "31B", "31C"}


_INDIA_RE = re.compile(
    r"\b(?:india|indian|jammu\s+and\s+kashmir|j\s*&\s*k)\b",
    re.I,
)

_INSTRUMENT_RE = re.compile(
    r"\b(constitution|act|acts|code|statute|regulation|regulations|directive|"
    r"treaty|convention|charter|protocol|ordinance|rules|bylaws?|criminal "
    r"procedure|penal code|civil procedure|bharatiya\s+nyaya\s+sanhita|"
    r"bharatiya\s+nagarik\s+suraksha\s+sanhita|bharatiya\s+sakshya\s+adhiniyam|"
    r"indian\s+penal\s+code|code\s+of\s+criminal\s+procedure|"
    r"indian\s+evidence\s+act|ipc|crpc|cpc|bns|bnss|bsa|gdpr|echr|iccpr|"
    r"icescr|ucc|u\.?s\.?c|c\.?f\.?r|agreement|contract|lease|deed|"
    r"association|memorandum)\b",
    re.I,
)

_NON_CONSTITUTIONAL_CUE_RE = re.compile(
    r"\b(limitation|schedule|prescribed period|limitation period|"
    r"filing deadline|time limit for filing)\b",
    re.I,
)

_CONSTITUTIONAL_CUE_RE = re.compile(
    r"\b(constitution|fundamental rights?|directive principles?|"
    r"constitutional amendment|constitutional validity|"
    r"right to life|equality before law|writ jurisdiction)\b",
    re.I,
)


def _is_indian_jurisdiction(jurisdiction: str) -> bool:
    value = str(jurisdiction or "").strip().upper()
    return value in {"IN", "IND", "INDIA"} or bool(_INDIA_RE.search(value))


def _is_indian_constitution_reference(
    question: str,
    jurisdiction: str = "GLOBAL",
    provision: re.Match | None = None,
) -> bool:
    """Recognise a high-confidence Indian constitutional article reference."""
    q = " ".join((question or "").split())
    if not provision or provision.group(1).lower().startswith("sec"):
        return False

    article_number = provision.group(2).upper()
    india_context = _is_indian_jurisdiction(jurisdiction) or bool(_INDIA_RE.search(q))

    if not india_context:
        return False

    if re.search(r"\bconstitution\s+of\s+india\b", q, re.I):
        return True

    if _CONSTITUTIONAL_CUE_RE.search(q):
        return True

    if _NON_CONSTITUTIONAL_CUE_RE.search(q):
        return False

    return article_number in _INDIAN_CONSTITUTION_ARTICLES


def clarification_for(question: str, jurisdiction: str = "GLOBAL") -> dict | None:
    q = " ".join((question or "").split())
    if not q:
        return None

    # Agenda numbers are not globally unique: they need an issuing body and date/session.
    agenda = re.search(r"\bagenda\s*(?:no\.?|number)?\s*#?\s*(\d+[A-Za-z]?)\b", q, re.I)
    if agenda:
        has_issuer = bool(re.search(
            r"\b(parliament|lok sabha|rajya sabha|un|united nations|security council|"
            r"assembly|committee|council|board|cabinet|municipal|company|organisation|organization)\b",
            q, re.I
        ))
        has_session = bool(re.search(r"\b(session|meeting|dated|on\s+\d|\b20\d{2}\b)\b", q, re.I))
        if not (has_issuer and has_session):
            return {
                "code": "ambiguous_agenda_reference",
                "term": agenda.group(0),
                "question": (
                    f"Which organisation or legislative body issued Agenda {agenda.group(1)}, "
                    "and for which meeting, session, or date?"
                ),
                "reason": "Agenda numbers are reused by different organisations and sessions.",
            }

    # A numbered resolution requires the issuing institution and, often, year/date.
    resolution = re.search(r"\bresolution\s*(?:no\.?|number)?\s*#?\s*(\d{1,5})\b", q, re.I)
    if resolution:
        has_issuer = bool(re.search(
            r"\b(un|united nations|security council|general assembly|parliament|"
            r"council of europe|eu|european union|court|municipal|legislature)\b", q, re.I
        ))
        has_date = bool(re.search(r"\b(19|20)\d{2}\b", q))
        if not (has_issuer and has_date):
            return {
                "code": "ambiguous_resolution_reference",
                "term": resolution.group(0),
                "question": (
                    f"Which body issued Resolution {resolution.group(1)}, and what year or date "
                    "should I use?"
                ),
                "reason": "Resolution numbers are not unique across institutions or years.",
            }

    # Article/section numbers without an instrument need clarification unless
    # a high-confidence jurisdiction-specific provision can be identified.
    provision = re.search(r"\b(art(?:icle)?|sec(?:tion)?)\s*\.?\s*(\d+[A-Za-z]?)\b", q, re.I)
    if provision:
        has_instrument = bool(_INSTRUMENT_RE.search(q))

        if not has_instrument and _is_indian_constitution_reference(
            q, jurisdiction, provision
        ):
            return None

        if not has_instrument:
            return {
                "code": "ambiguous_legal_provision",
                "term": provision.group(0),
                "question": (
                    f"Which law or legal instrument contains {provision.group(0)}? "
                    "Please provide its name and, if relevant, the country or jurisdiction."
                ),
                "reason": "Provision numbers repeat across different laws and jurisdictions.",
            }

    return None


_SPECIFIC_AUTHORITY_RE = re.compile(
    r"\b(?:art(?:icle)?|sec(?:tion)?|rule|order)\.?\s*\d+"
    r"|\bacts?,?\s+(?:of\s+)?(?:18|19|20)\d{2}\b"
    r"|\bresolution\s+(?:no\.?\s*)?\d+",
    re.I,
)

_CASE_NAME_RE = re.compile(r"\b[A-Z][\w.&'-]*\s+(?:v\.?|vs\.?)\s+[A-Z]")


def names_specific_authority(question: str) -> bool:
    """True when the question asks about a named provision, case or numbered instrument.

    Such questions cannot be answered responsibly without the actual source, so the
    API abstains if retrieval finds none. Broad conceptual questions are answered
    as clearly labelled general information instead.
    """
    text = question or ""
    return bool(_SPECIFIC_AUTHORITY_RE.search(text) or _CASE_NAME_RE.search(text))
