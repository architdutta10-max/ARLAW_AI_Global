from __future__ import annotations

import hashlib
import io
import json
import os
import re
import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from .config import STATIC_DIR, UPLOAD_DIR, TOP_K
from .knowledge import init_db, add_source, search, list_sources, seed_builtin_knowledge
from .llm import generate, provider_order, classify_task, fit_context
from .ambiguity import clarification_for, names_specific_authority
from .legal_governance import init_governance_db, coverage_report, jurisdiction_source_inventory
from .crisis import is_violence_disclosure, safety_answer
from .scope import assess_scope, is_science_query, SCOPE_REFUSAL, SCIENCE_REFUSAL
from .web_research import search_web, web_research_status

VERSION = "5.5.1"
# Universal mode: answer any topic. Law/economics questions still use the full
# source-grounded pipeline. Set ARLAW_UNIVERSAL_MODE=false to restore the old topic gate.
UNIVERSAL_MODE = os.getenv("ARLAW_UNIVERSAL_MODE", "true").strip().lower() in {"1", "true", "yes", "on"}
# By default a legal question with no matching indexed source is still answered, as clearly
# labelled general information. Set ARLAW_LEGAL_ABSTAIN=true to refuse instead.
# Science questions (physics, chemistry, biology, ...) are declined. Set ARLAW_BLOCK_SCIENCE=false to allow them.
BLOCK_SCIENCE = os.getenv("ARLAW_BLOCK_SCIENCE", "true").strip().lower() in {"1", "true", "yes", "on"}
LEGAL_ABSTAIN = os.getenv("ARLAW_LEGAL_ABSTAIN", "false").strip().lower() in {"1", "true", "yes", "on"}
MAX_UPLOAD_BYTES = int(os.getenv("ARLAW_MAX_UPLOAD_BYTES", str(20 * 1024 * 1024)))
MAX_PDF_PAGES = int(os.getenv("ARLAW_MAX_PDF_PAGES", "300"))
CHAT_RATE_LIMIT = int(os.getenv("ARLAW_CHAT_RATE_LIMIT", "20"))
UPLOAD_RATE_LIMIT = int(os.getenv("ARLAW_UPLOAD_RATE_LIMIT", "5"))
RATE_WINDOW_SECONDS = 60

# Process-local protection. For multi-worker/multi-instance production deployments,
# put rate limiting at the reverse proxy or use a shared Redis-backed limiter.
_rate_lock = threading.Lock()
_rate_events: dict[tuple[str, str], deque[float]] = defaultdict(deque)


def _client_key(request: Request) -> str:
    # Do not trust X-Forwarded-For from arbitrary clients. Render terminates TLS
    # and supplies the ASGI client address; proxy-specific trust can be configured later.
    return request.client.host if request.client else "unknown"


def _rate_limit(request: Request, bucket: str, limit: int) -> None:
    now = time.monotonic()
    key = (_client_key(request), bucket)
    with _rate_lock:
        events = _rate_events[key]
        while events and now - events[0] >= RATE_WINDOW_SECONDS:
            events.popleft()
        if len(events) >= limit:
            retry = max(1, int(RATE_WINDOW_SECONDS - (now - events[0])))
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please wait before trying again.",
                headers={"Retry-After": str(retry)},
            )
        events.append(now)
        # Bound memory if many client addresses are seen.
        if len(_rate_events) > 10000:
            stale = [k for k, q in _rate_events.items() if not q or now - q[-1] >= RATE_WINDOW_SECONDS]
            for stale_key in stale:
                _rate_events.pop(stale_key, None)


def _jurisdiction_codes() -> set[str]:
    data = json.loads((Path(__file__).parent / "jurisdictions.json").read_text(encoding="utf-8"))
    return {
        str(item["code"]).upper()
        for group in data.get("groups", [])
        for item in group.get("items", [])
        if item.get("code")
    }


SUPPORTED_JURISDICTIONS = _jurisdiction_codes()


def _jurisdiction_name_markers() -> list[tuple[str, re.Pattern]]:
    """Build country/territory name detection from the live selector registry.

    This keeps GLOBAL routing aligned with every selectable jurisdiction instead
    of silently limiting detection to a hand-maintained subset.
    """
    data = json.loads((Path(__file__).parent / "jurisdictions.json").read_text(encoding="utf-8"))
    markers = []
    for group in data.get("groups", []):
        for item in group.get("items", []):
            code = str(item.get("code", "")).upper().strip()
            name = str(item.get("name", "")).strip()
            if code in SUPPORTED_JURISDICTIONS and name:
                markers.append((code, re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)", re.I)))
    # Match longer territory names before parent-country names.
    return sorted(markers, key=lambda item: len(item[1].pattern), reverse=True)


_JURISDICTION_NAME_MARKERS = _jurisdiction_name_markers()


# Explicit jurisdiction routing is applied only when the user selects GLOBAL.
# A deliberate country selection remains authoritative and is never silently overridden.
_JURISDICTION_MARKERS = (
    ("IN", re.compile(
        r"\b(?:india|indian|rbi|reserve bank of india|constitution of india|supreme court of india|"
        r"bharatiya nyaya sanhita|bharatiya nagarik suraksha sanhita|bharatiya sakshya adhiniyam|"
        r"digital personal data protection|dpdp act|indian contract act|limitation act,?\s*1963|"
        r"bns\s*,?\s*2023|bnss\s*,?\s*2023|bsa\s*,?\s*2023)\b", re.I
    )),
    ("DE", re.compile(r"\b(?:germany|german)\b", re.I)),
    ("UK", re.compile(r"\b(?:united kingdom|u\.?k\.?|british|england and wales|scotland|northern ireland)\b", re.I)),
    ("US", re.compile(r"\b(?:united states|u\.?s\.?a?\.?|american)\b", re.I)),
    ("EU", re.compile(r"\b(?:european union|e\.?u\.?|eu law|eu regulation|gdpr)\b", re.I)),
    ("SG", re.compile(r"\b(?:singapore|singaporean)\b", re.I)),
    ("CA", re.compile(r"\b(?:canada|canadian)\b", re.I)),
    ("AU", re.compile(r"\b(?:australia|australian)\b", re.I)),
    ("NZ", re.compile(r"\b(?:new zealand)\b", re.I)),
    ("BD", re.compile(r"\b(?:bangladesh|bangladeshi)\b", re.I)),
    ("PK", re.compile(r"\b(?:pakistan|pakistani)\b", re.I)),
    ("FR", re.compile(r"\b(?:france|french)\b", re.I)),
    ("IE", re.compile(r"\b(?:ireland|irish)\b", re.I)),
)
_INTERNATIONAL_MARKER = re.compile(
    r"\b(?:international law|international trade|international approach(?:es)?|"
    r"international framework(?:s)?|international standard(?:s)?|cross-border|cross border|"
    r"international sanctions|sanctions?|transnational)\b", re.I
)
_LEGAL_TOPIC_MARKER = re.compile(
    r"\b(?:law|laws|legal|court|case|statute|constitution|regulation|regulatory|"
    r"rights|contract|fraud|sanctions?|cartel|antitrust|competition|privacy|"
    r"data protection|jurisdiction|criminal|civil|burden of proof|rbi|compliance|liability|"
    r"international trade|trade law|trade compliance|export[- ]controls?|"
    r"import[- ]export|customs law|tariffs?|embargo(?:es)?)\b",
    re.I,
)
_QUESTION_HEADING = re.compile(
    r"(?im)^[\s\u200b\ufeff]*(?:#{1,6}\s*)?(?:\*\*)?(?:QUESTION\s+)?"
    r"(\d{1,2})\s*(?:\\?[.)\u2014\u2013:?-])\s*"
    r"(.*?)(?:\*\*)?\s*$"
)


def _split_research_sections(question: str) -> list[dict]:
    """Split explicitly numbered QUESTION headings without splitting ordinary prose."""
    matches = list(_QUESTION_HEADING.finditer(question or ""))
    if len(matches) < 2:
        return [{"number": None, "title": "", "text": question or ""}]
    sections = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(question)
        body = (question[start:end] or "").strip()
        sections.append({
            "number": int(match.group(1)),
            "title": (match.group(2) or "").strip(),
            "text": body,
        })
    return sections


def _explicit_jurisdictions(text: str) -> list[str]:
    """Return explicitly named jurisdictions, including every selector entry."""
    value = text or ""
    # Preserve established alias ordering for backwards compatibility, then add
    # registry-driven names for every selector entry not covered by those aliases.
    found = [code for code, pattern in _JURISDICTION_MARKERS if pattern.search(value)]
    found.extend(code for code, pattern in _JURISDICTION_NAME_MARKERS if pattern.search(value))
    if _INTERNATIONAL_MARKER.search(value) and "INTL" in SUPPORTED_JURISDICTIONS:
        found.append("INTL")
    # A named sub-jurisdiction is more precise than the broad UK selector.
    if any(code in found for code in ("ENG-WAL", "SCO", "NIR")):
        found = [code for code in found if code != "UK"]
    # Preserve order while removing duplicates and unsupported codes.
    return list(dict.fromkeys(code for code in found if code in SUPPORTED_JURISDICTIONS))


LEGAL_TASKS = {
    "legal_research", "civil_procedure", "lawyer_assistance",
    "judicial_research", "document_review",
}


_FOUNDATIONAL_LEGAL_QUESTION = re.compile(
    r"(?is)^\s*(?:"
    r"what\s+is\s+(?:judicial\s+review|a\s+statute|a\s+judgment|"
    r"the\s+supreme\s+court|a\s+fundamental\s+right|a\s+directive\s+principle)"
    r"|what\s+does\s+judicial\s+review\s+mean"
    r"|what\s+is\s+the\s+difference\s+between\s+(?:a\s+)?statute\s+and\s+(?:a\s+)?judgment"
    r"|what\s+is\s+the\s+difference\s+between\s+a\s+fundamental\s+right\s+and\s+a\s+directive\s+principle"
    r"|which\s+article\s+(?:of\s+the\s+constitution\s+of\s+india\s+)?(?:protects|guarantees)\s+"
    r"(?:life\s+and\s+personal\s+liberty|equality\s+before\s+the\s+law|equal\s+protection)"
    r"|why\s+should\s+(?:an?\s+)?(?:ai|researcher|lawyer)\s+(?:check|verify)\s+(?:the\s+)?latest\s+(?:official\s+)?(?:law|court\s+decisions?)"
    r")\s*[?.!]*\s*$",
    re.I,
)


def _must_abstain_without_legal_sources(
    task: str, use_knowledge: bool, hits: list, *, external_results=None,
    question: str = "",
) -> bool:
    """Require retrieved legal knowledge; web results are discovery leads only.

    external_results is accepted for compatibility and observability, but it
    never substitutes for jurisdiction-matched legal knowledge sources.
    """
    if task not in LEGAL_TASKS or (use_knowledge and hits):
        return False
    # Answer stable, introductory definitions without forcing a source lookup.
    # Current law, fact patterns and case-specific questions remain fail-closed.
    return not bool(_FOUNDATIONAL_LEGAL_QUESTION.fullmatch(str(question or "")))


def _section_task(text: str) -> str:
    """Route explicit legal/regulatory questions to legal research before economics."""
    text = text or ""
    task = classify_task(text)

    # Explicit legal and regulatory signals take priority over economics.
    # Broad terms such as "competition" and "international trade" are
    # deliberately excluded because they also describe ordinary economics.
    explicit_legal_context = re.compile(
        r"\b(?:"
        r"legal|court|case|statute|constitution|constitutional|"
        r"regulation|regulatory|rights|contract|fraud|sanctions?|"
        r"antitrust|privacy|data protection|jurisdiction|criminal|civil|"
        r"burden of proof|compliance|liability|rbi|gdpr|"
        r"supreme court|export[- ]controls?|customs law|trade compliance|"
        r"embargo(?:es)?|competition law|cartelisation|cartelization"
        r")\b",
        re.I,
    )

    # In introductory economics, "legal maximum price" and "legal minimum wage"
    # describe price controls, not a request for legal research. Strip only these
    # exact phrases before applying the legal-intent override; references to Acts,
    # statutes, courts, sections and codes remain legal.
    routing_text = re.sub(
        r"\blegal\s+(?=(?:maximum\s+price|price\s+ceiling|"
        r"minimum\s+wage|wage\s+floor)\b)",
        "",
        text,
        flags=re.IGNORECASE,
    )
    if explicit_legal_context.search(routing_text):
        return "legal_research"

    if task in {"finance_tax", "accounting", "ca_tax", "general"} and _LEGAL_TOPIC_MARKER.search(text):
        return "legal_research"

    return task


def _split_numbered_questions_fallback(question: str):
    """Split sequential numbered questions while preserving wrapped lines."""
    import re

    lines = (question or "").splitlines()
    starts = []

    pattern = re.compile(
        r"^[\s\u200b\ufeff]*(?:Q(?:uestion)?\s*)?(\d{1,2})\\?[.)]\s+(.+?)\s*$",
        re.IGNORECASE,
    )

    for index, line in enumerate(lines):
        match = pattern.match(line)
        if match:
            starts.append((index, int(match.group(1)), match.group(2)))

    if len(starts) < 2 or starts[0][1] != 1:
        return []

    numbers = [item[1] for item in starts]
    if numbers != list(range(1, len(numbers) + 1)):
        return []

    sections = []
    preamble = "\n".join(lines[:starts[0][0]]).strip()

    for position, (line_index, number, first_line) in enumerate(starts):
        end = (
            starts[position + 1][0]
            if position + 1 < len(starts)
            else len(lines)
        )

        continuation = "\n".join(lines[line_index + 1:end]).strip()
        body = first_line

        if continuation:
            body += "\n" + continuation

        if position == 0 and preamble:
            body = preamble + "\n" + body

        sections.append({
            "number": number,
            "title": "",
            "text": body.strip(),
        })

    return sections


def _interleave_hits_by_question(hits):
    """Round-robin evidence across questions so early questions cannot monopolise context."""
    buckets = {}
    unassigned = []
    for hit in hits:
        questions = hit.get("matched_question_ids") or hit.get("matched_questions") or (
            [hit.get("matched_question")]
            if hit.get("matched_question") is not None else []
        )
        if not questions:
            unassigned.append(hit)
            continue
        for number in questions:
            buckets.setdefault(number, []).append(hit)

    ordered = []
    seen = set()
    question_order = sorted(
        buckets,
        key=lambda value: (value is None, value if isinstance(value, int) else str(value)),
    )
    depth = 0
    while True:
        added = False
        for number in question_order:
            bucket = buckets[number]
            if depth < len(bucket):
                hit = bucket[depth]
                key = hit.get("_dedupe_key", id(hit))
                if key not in seen:
                    ordered.append(hit)
                    seen.add(key)
                added = True
        if not added:
            break
        depth += 1

    for hit in unassigned:
        key = hit.get("_dedupe_key", id(hit))
        if key not in seen:
            ordered.append(hit)
            seen.add(key)
    return ordered


def _retrieve_request(question: str, selected_jurisdiction: str, top_k: int):
    """Retrieve per question and per explicit jurisdiction for GLOBAL/mixed prompts.

    Returns (hits, coverage, aggregate_task). If a specific jurisdiction is selected,
    it remains the sole jurisdiction searched. Missing sources are recorded per section.
    """
    sections = _split_research_sections(question)

    # Support plain numbered question lists when the standard
    # research-section parser does not split them.
    if len(sections) <= 1:
        numbered_sections = _split_numbered_questions_fallback(question)
        if numbered_sections:
            sections = numbered_sections

    combined_hits = []
    seen_ids = set()
    coverage = []
    section_tasks = []

    for section_index, section in enumerate(sections, start=1):
        # section_id is unique across the whole request. Numbered lists often restart
        # at 1 under separate subject headings; the visible question number alone
        # must never be used as the evidence-association key.
        section_id = section_index
        # The heading often carries the jurisdiction/topic (e.g. "Privacy: Germany").
        # Keep it in the routing/search query rather than silently dropping it.
        body = section["text"] or question
        text = (section.get("title", "") + "\n" + body).strip()
        section_task = _section_task(text)
        section_tasks.append(section_task)
        if selected_jurisdiction != "GLOBAL":
            jurisdictions = [selected_jurisdiction]
        else:
            jurisdictions = _explicit_jurisdictions(text) or ["GLOBAL"]

        per_jurisdiction = []
        # Allocate source slots across jurisdictions before packing the context.
        # One country must not consume the entire context budget in a global query.
        # Preserve up to three sources per question and jurisdiction.
        # The overall 24-source cap is removed so later questions retain evidence.
        requested_k = min(max(int(top_k), 1), 3)
        if len(jurisdictions) >= 2:
            per_jurisdiction_k = 1
        else:
            per_jurisdiction_k = requested_k
        for code in jurisdictions:
            section_hits = search(text, per_jurisdiction_k, code, section_task)
            per_jurisdiction.append({"jurisdiction": code, "sources": len(section_hits)})
            for hit in section_hits:
                source_id = hit.get("id")
                dedupe_key = (code, source_id) if source_id is not None else (
                    hit.get("title"), hit.get("jurisdiction"), hit.get("content", "")[:120]
                )
                if dedupe_key in seen_ids:
                    for existing_hit in combined_hits:
                        if existing_hit.get("_dedupe_key") == dedupe_key:
                            matched = existing_hit.setdefault(
                                "matched_questions", []
                            )
                            question_number = section.get("number")
                            matched_ids = existing_hit.setdefault("matched_question_ids", [])
                            if section_id not in matched_ids:
                                matched_ids.append(section_id)
                            if question_number is not None and question_number not in matched:
                                matched.append(question_number)
                            break
                    continue

                seen_ids.add(dedupe_key)
                hit = dict(hit)
                hit["_dedupe_key"] = dedupe_key
                hit["matched_question"] = section.get("number")
                hit["matched_questions"] = (
                    [section.get("number")]
                    if section.get("number") is not None
                    else []
                )
                hit["matched_question_ids"] = [section_id]
                combined_hits.append(hit)

        retrieved_codes = [item["jurisdiction"] for item in per_jurisdiction if item["sources"]]
        missing_codes = [item["jurisdiction"] for item in per_jurisdiction if not item["sources"]]
        coverage.append({
            "question": section.get("number"),
            "question_id": section_id,
            "title": section.get("title", ""),
            "jurisdictions_searched": jurisdictions,
            "jurisdictions_with_sources": retrieved_codes,
            "jurisdictions_without_sources": missing_codes,
            "status": "retrieved" if retrieved_codes and not missing_codes else
                      "partial" if retrieved_codes else "no_sources",
        })

    # Legal research takes precedence for a mixed prompt containing legal issues;
    # the specialist prompt then enforces source-backed answers and gap disclosure.
    legal_tasks = {
        "legal_research", "civil_procedure", "lawyer_assistance",
        "judicial_research", "document_review",
    }
    aggregate_task = "legal_research" if any(task in legal_tasks for task in section_tasks) else classify_task(question)
    return combined_hits, coverage, aggregate_task


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    init_governance_db()
    seed_builtin_knowledge()
    yield


app = FastAPI(
    title="ARLAW AI Global",
    version=VERSION,
    description="Jurisdiction-aware AI for legal, economic and judicial-system research and workflow assistance",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Cache-Control", "no-store" if request.url.path.startswith("/api/") else "public, max-age=300")
    return response


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/models")
def optional_models():
    from .optional_models import model_catalog
    return model_catalog()


class HFInferenceRequest(BaseModel):
    text: str = Field(min_length=1, max_length=12000)
    task: str = Field(default="sentiment-analysis", max_length=64)
    model: str | None = Field(default=None, max_length=256)
    candidate_labels: list[str] | None = Field(default=None, max_length=20)


@app.post("/api/models/huggingface")
def huggingface_inference(req: HFInferenceRequest):
    from .optional_models import run_hf_text
    try:
        return run_hf_text(req.text, req.task, req.model, req.candidate_labels)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503 if isinstance(exc, RuntimeError) else 400, detail=str(exc)) from exc


@app.post("/api/models/vision/{model_name}")
async def vision_inference(model_name: str, file: UploadFile = File(...)):
    if model_name not in {"mobilenet", "resnet50", "vgg16"}:
        raise HTTPException(status_code=404, detail="Unknown vision model")
    if file.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(status_code=415, detail="Upload a JPEG, PNG or WebP image")
    payload = await file.read(8 * 1024 * 1024 + 1)
    if len(payload) > 8 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image exceeds 8 MB limit")
    try:
        from .optional_models import classify_image
        return {"model": model_name, "predictions": classify_image(model_name, payload)}
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503 if isinstance(exc, RuntimeError) else 400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Image could not be decoded or classified") from exc


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "product": "ARLAW AI Global",
        "version": VERSION,
        "mode": "local-and-cloud-hybrid",
        "disclaimer": "Research and workflow assistance only; not professional representation, certification or judicial decision-making.",
    }


@app.get("/api/legal/coverage")
def legal_coverage():
    """Return explicit source-inventory status; this is not a legal accuracy score."""
    return coverage_report()


@app.get("/api/legal/jurisdictions/{code}/sources")
def legal_jurisdiction_sources(code: str):
    try:
        return jurisdiction_source_inventory(code)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown jurisdiction code") from exc


@app.get("/api/capabilities")
def capabilities():
    return {
        "professional_workspaces": [
            {"id": "lawyer_assistance", "name": "Lawyer & Advocate Assistance", "scope": "Research, issue spotting, drafting support and matter organisation", "boundary": "Does not represent clients or certify court filings."},
            {"id": "accounting", "name": "Accounting Support", "scope": "Bookkeeping explanations, reconciliations and financial statement analysis", "boundary": "Does not certify accounts or conduct statutory audits."},
            {"id": "ca_tax", "name": "CA & Tax Support", "scope": "Tax research, worked calculations and compliance preparation", "boundary": "Does not sign, attest, certify or conduct regulated audits."},
            {"id": "judicial_research", "name": "Judicial Research Support", "scope": "Neutral issue, evidence and precedent organisation", "boundary": "Does not determine guilt, liability, credibility or case outcomes."},
            {"id": "legal_research", "name": "Legal Research", "scope": "Jurisdiction-aware legal information and source-grounded research", "boundary": "Not a substitute for qualified legal advice."},
        ],
        "supported_languages_prompted": ["English", "Hindi", "Bengali", "other languages when supported by the configured model"],
        "verification": "Citation labels and paragraph coverage are formatting checks. Exact quote matching is available as a narrow text-presence check; semantic proposition support, source authenticity, currency and legal correctness are not automatically certified.",
        "security_note": "Use authentication, shared rate limiting, persistent storage and independent security review before accepting confidential or privileged records.",
    }


@app.get("/api/health/model")
def model_health():
    providers = provider_order()
    return {
        "providers": providers,
        "primary_provider": providers[0] if providers else None,
        "groq_configured": bool(os.getenv("GROQ_API_KEY", "").strip()),
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY", "").strip()),
        "gemini_model": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        "gemini_fallback_models": [
            item.strip()
            for item in os.getenv(
                "GEMINI_FALLBACK_MODELS", "gemini-3.1-flash-lite,gemini-3.8-flash"
            ).split(",")
            if item.strip()
        ],
        "ollama_enabled": os.getenv("OLLAMA_ENABLED", "true").lower() in {"1", "true", "yes", "on"},
        "ollama_model": os.getenv("OLLAMA_MODEL", "qwen3:8b"),
        "local_models": True,
        "multi_model_review": False,
    }


@app.get("/api/research/status")
def research_status():
    return web_research_status()


@app.get("/api/jurisdictions")
def jurisdictions():
    return json.loads((Path(__file__).parent / "jurisdictions.json").read_text(encoding="utf-8"))


@app.get("/api/registry")
def source_registry():
    return json.loads((Path(__file__).parent / "sources_registry.json").read_text(encoding="utf-8"))


@app.get("/api/coverage")
def legal_source_coverage():
    """Report source-registry presence without pretending it is corpus completeness."""
    registry = source_registry()
    by_jurisdiction = {}
    for item in registry.get("sources", []):
        code = str(item.get("jurisdiction", "GLOBAL")).upper()
        by_jurisdiction.setdefault(code, []).append({
            "name": item.get("name", "Unnamed source"),
            "url": item.get("url", ""),
            "type": item.get("type", "unspecified"),
            "authority": item.get("authority", "unspecified"),
        })
    jurisdictions_data = json.loads((Path(__file__).parent / "jurisdictions.json").read_text(encoding="utf-8"))
    rows = []
    for group in jurisdictions_data.get("groups", []):
        for item in group.get("items", []):
            code = str(item.get("code", "")).upper()
            sources = by_jurisdiction.get(code, [])
            rows.append({
                "code": code,
                "name": item.get("name", code),
                "registry_source_count": len(sources),
                "coverage_status": "official_or_listed_starting_points" if sources else "no_curated_source_registered",
                "sources": sources,
            })
    return {
        "coverage_scope": "Registry inventory only; does not prove that full text is indexed, current, comprehensive, or legally authoritative for every issue.",
        "jurisdictions": rows,
        "registered_source_count": sum(len(items) for items in by_jurisdiction.values()),
    }


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=14000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=30)
    jurisdiction: str = Field(default="IN", min_length=1, max_length=80)
    use_knowledge: bool = True

    @field_validator("jurisdiction")
    @classmethod
    def validate_jurisdiction(cls, value: str) -> str:
        normalized = value.strip().upper()
        if normalized not in SUPPORTED_JURISDICTIONS:
            raise ValueError("Unsupported jurisdiction code. Select a code from /api/jurisdictions.")
        return normalized




def _is_explicit_indian_article_370_question(question: str) -> bool:
    """Resolve explicitly Indian Article 370 questions to the Indian Constitution."""
    text = str(question or "")
    has_article = re.search(r"\b(?:article|art\.?)\s*370\b", text, re.I)
    has_india = re.search(
        r"\b(?:india|indian|jammu\s+and\s+kashmir|j\s*&\s*k)\b",
        text,
        re.I,
    )
    return bool(has_article and has_india)



def _contextual_research_query(question: str, messages: list) -> str:
    """Recover the original numbered research request for follow-up turns.

    The conversational model still receives the original message history.
    This helper ensures retrieval and web research also use the original
    question set rather than searching only a short follow-up instruction.
    """
    current = str(question or "").strip()

    continuation = re.search(
        r"^\s*(?:(?:please|now)\s+)*(?:"
        r"solve|answer|continue|finish|complete|do|explain|elaborate|"
        r"summarize|summarise|give|fix|troubleshoot|resolve|correct|"
        r"handle|address|"
        r"remaining\b|the\s+rest\b"
        r")",
        current,
        re.I,
    )

    if not continuation:
        return current

    numbered_pattern = re.compile(
        r"^\s*(?:Q(?:uestion)?\s*)?\d{1,2}\s*[.):\-]\s+",
        re.I | re.M,
    )

    # Search earlier user turns, newest first. Prefer a numbered question set.
    for item in reversed(list(messages or [])[:-1]):
        if not isinstance(item, dict) or item.get("role") != "user":
            continue

        previous = str(item.get("content") or "").strip()
        if not previous:
            continue

        if len(numbered_pattern.findall(previous)) >= 2:
            return previous

    # Fallback: recover a substantial earlier research prompt.
    for item in reversed(list(messages or [])[:-1]):
        if not isinstance(item, dict) or item.get("role") != "user":
            continue

        previous = str(item.get("content") or "").strip()
        if (
            len(previous) >= 250
            and re.search(
                r"\b(legal|law|article|section|constitution|contract|"
                r"judgment|court|statute|jurisdiction|economics)\b",
                previous,
                re.I,
            )
        ):
            return previous

    return current


@app.post("/api/chat")
def chat(req: ChatRequest, request: Request):
    _rate_limit(request, "chat", CHAT_RATE_LIMIT)
    messages = [m.model_dump() for m in req.messages]
    last = next((m for m in reversed(messages) if m.get("role") == "user"), None)
    if not last:
        raise HTTPException(400, "A user message is required.")
    question = last["content"]
    if is_violence_disclosure(question):
        return {
            "answer": safety_answer(req.jurisdiction), "citations": [], "model_connected": None,
            "model": {"provider": None, "model": None, "task": "safety"},
            "jurisdiction": req.jurisdiction, "task": "safety",
            "citation_validation": {"status": "not_applicable"}, "quality": None, "quality_warning": None,
            "incomplete": False, "needs_clarification": False, "clarification": None,
        }
    clarification = clarification_for(question, req.jurisdiction)
    if clarification and clarification["code"] == "ambiguous_legal_provision" and UNIVERSAL_MODE and not assess_scope(question, messages)["in_scope"]:
        clarification = None  # "Section 3 of my essay" is not a legal reference
    if _is_explicit_indian_article_370_question(question):
        clarification = None

    if clarification:
        return {
            "answer": (
                "I need one detail before I can answer accurately.\n\n"
                + clarification["question"]
                + "\n\nI will not assume which document, authority, or jurisdiction you mean."
            ),
            "citations": [],
            "model_connected": None,
            "model": {"provider": None, "model": None, "task": classify_task(question)},
            "jurisdiction": req.jurisdiction,
            "task": classify_task(question),
            "citation_validation": {"status": "not_applicable", "scope": "Clarification requested before research."},
            "quality": None,
            "quality_warning": "The question is underspecified; no legal conclusion has been generated.",
            "incomplete": False,
            "needs_clarification": True,
            "clarification": clarification,
        }
    research_question = _contextual_research_query(question, messages)
    scope = assess_scope(question, messages)
    if not scope.get('in_scope') and research_question != question:
        scope = assess_scope(research_question, messages)
    if BLOCK_SCIENCE and is_science_query(question, messages):
        return {
            "answer": SCIENCE_REFUSAL, "citations": [], "model_connected": None,
            "model": {"provider": None, "model": None, "task": "out_of_scope"},
            "jurisdiction": req.jurisdiction, "task": "out_of_scope",
            "scope": {"in_scope": False, "categories": ["science"], "inherited": False},
            "citation_validation": {"status": "not_applicable"},
            "quality": None, "quality_warning": None, "incomplete": False,
            "needs_clarification": False, "clarification": None,
        }
    general_chat = UNIVERSAL_MODE and not scope["in_scope"]
    if not scope["in_scope"] and not UNIVERSAL_MODE:
        return {
            "answer": SCOPE_REFUSAL, "citations": [], "model_connected": None,
            "model": {"provider": None, "model": None, "task": "out_of_scope"},
            "jurisdiction": req.jurisdiction, "task": "out_of_scope",
            "scope": scope, "citation_validation": {"status": "not_applicable"},
            "quality": None, "quality_warning": None, "incomplete": False,
            "needs_clarification": False, "clarification": None,
        }
    if general_chat:
        hits, retrieval_coverage, task = [], [], "universal"
    elif req.use_knowledge:
        hits, retrieval_coverage, task = _retrieve_request(research_question, req.jurisdiction, TOP_K)
    else:
        hits, retrieval_coverage, task = [], [], classify_task(research_question)
    # One shared external research packet is assembled before provider selection.
    # Every configured conversational model receives this same packet via generate().
    web_results = []
    web_error = None
    try:
        web_results = search_web(research_question, req.jurisdiction)
    except Exception as exc:
        # Never turn a failed search into invented evidence. Preserve the failure status.
        web_error = type(exc).__name__
    no_sources = _must_abstain_without_legal_sources(
        task, req.use_knowledge, hits, external_results=web_results,
        question=research_question,
    )
    no_legal_source = no_sources and LEGAL_ABSTAIN
    # Legal answers are fail-closed: broad conceptual questions also abstain when
    # no jurisdiction-matched evidence is available. A fluent model-memory answer
    # is not an acceptable substitute for a verified legal source.
    if no_legal_source:
        return {
            "answer": (
                f"I could not retrieve a jurisdiction-matched legal source for {req.jurisdiction} that covers this question. "
                "To avoid guessing, I cannot give a source-backed answer about a specific provision or case from the current knowledge base. "
                "Add or locate the relevant official statute, regulation or judgment (Knowledge library), then retry."
            ),
            "citations": [],
            "model_connected": None,
            "model": {"provider": None, "model": None, "task": task},
            "jurisdiction": req.jurisdiction,
            "task": task,
            "retrieval_coverage": retrieval_coverage,
            "web_research": {
                "status": ("results_retrieved_unverified_not_used_as_legal_authority" if web_results else ("failed" if web_error else "unavailable_or_no_results")),
                "provider": "tavily" if web_results else web_research_status().get("provider"),
                "results_count": len(web_results), "error_type": web_error,
                "limitation": web_research_status().get("limitation"),
            },
            "citation_validation": {
                "status": "no_retrieved_citations", "cited": [], "valid": [], "invalid": [],
                "paragraphs_checked": 0, "paragraphs_with_citations": 0, "uncited_paragraphs": 0,
                "coverage_status": "no_retrieved_sources",
                "scope": "No jurisdiction-matched source was retrieved; no legal conclusion was generated.",
            },
            "quality": None,
            "quality_warning": "No jurisdiction-matched legal source was retrieved. No legal conclusion was generated.",
            "incomplete": False,
            "needs_clarification": False,
            "clarification": None,
        }
    # Spread source entries across numbered questions before applying the shared
    # context budget. This prevents early questions from monopolising the packet.
    hits = _interleave_hits_by_question(hits)
    context = []
    citations = []
    for i, hit in enumerate(hits, 1):
        label = f"S{i}"
        context.append(
            f"[{label}] {hit['title']} | Jurisdiction: {hit['jurisdiction']} | "
            f"Jurisdiction relationship: {hit.get('jurisdiction_relation', 'unspecified')} | "
            f"Declared authority: {hit['authority']} (ranking priority {hit.get('authority_priority', 0)}; not independently verified) | "
            f"Language: {hit['language']} | Recorded date: {hit['as_of'] or 'not supplied'} "
            f"(does not establish current validity) | URL: {hit['source_url'] or 'not supplied'}\n{hit['content']}"
        )
        citations.append({
            "label": label,
            "title": hit["title"],
            "jurisdiction": hit["jurisdiction"],
            "jurisdiction_relation": hit.get("jurisdiction_relation", "unspecified"),
            "authority": hit["authority"],
            "authority_priority": hit.get("authority_priority", 0),
            "language": hit["language"],
            "category": hit.get("category", "general"),
            "retrieval_relevance": hit.get("relevance"),
            "as_of": hit["as_of"],
            "url": hit["source_url"],
        })
    for item in web_results:
        label = f"S{len(citations) + 1}"
        context.append(
            f"[{label}] External web result: {item['title']} | URL: {item['url']} | "
            f"Published: {item.get('published_date') or 'not supplied'} | "
            f"Retrieved: {item['retrieved_at']} | Requested jurisdiction: {req.jurisdiction} "
            "(search metadata is not proof of jurisdiction, authority or current validity)\n"
            f"{item['content']}"
        )
        citations.append({
            "label": label, "title": item["title"], "jurisdiction": req.jurisdiction,
            "jurisdiction_relation": "external_search_result_not_verified",
            "authority": "unverified_web_result", "authority_priority": 0,
            "language": "und", "category": "external_web_search",
            "retrieval_relevance": item.get("score"), "as_of": item.get("published_date"),
            "url": item["url"], "retrieved_at": item["retrieved_at"],
        })
    # Give the model a per-question coverage map. This is essential for mixed prompts:
    # it must answer supported parts and explicitly mark unsupported jurisdictions.
    if context and retrieval_coverage:
        coverage_lines = ["REQUEST ROUTING AND SOURCE COVERAGE (not legal authority):"]
        for item in retrieval_coverage:
            label = f"Question {item['question']}" if item.get("question") is not None else "Question"
            coverage_lines.append(
                f"{label}: searched {', '.join(item['jurisdictions_searched'])}; "
                f"sources found for {', '.join(item['jurisdictions_with_sources']) or 'none'}; "
                f"no sources for {', '.join(item['jurisdictions_without_sources']) or 'none'}."
            )
        for item in retrieval_coverage:
            question_id = item.get("question_id")
            number = item.get("question")
            display = f"Question {number}" if number is not None else "Question"
            labels = [
                citation["label"]
                for citation, hit in zip(citations, hits)
                if question_id in (hit.get("matched_question_ids") or [])
            ]
            coverage_lines.append(
                f"{display} [section {question_id}] evidence labels: "
                f"{', '.join(labels) if labels else 'none'}."
            )
        coverage_lines.append(
            "Answer every numbered question independently and in its original order. "
            "Use the evidence labels mapped to that question; a source mapped to another question "
            "must not be treated as support unless its text actually supports the proposition. "
            "For a stable classroom definition with no mapped source, give a concise answer as general "
            "background and label it unverified; do not invent a citation. For current law, case outcomes, "
            "or exact dates and legal effects with no mapped source, say the source is insufficient and "
            "identify the official authority to check."
        )
        context[0] = "\n".join(coverage_lines) + "\n\n" + context[0]

    # Expose only the sources the model actually receives; otherwise the UI would
    # list (and the validator would accept) citations the model never saw.
    context_text, included = fit_context(context)
    citations = citations[:included]
    # Preserve the aggregate per-section routing decision through the model
    # gateway; reclassifying the full multi-question prompt can select the wrong specialist.
    context_text = f"ARLAW_ROUTED_TASK={task}\n" + context_text
    # Retrieval and generation must use the same original research request.
    # Keep the earlier conversation so the model can distinguish completed
    # answers from questions that still need an answer.
    generation_messages = list(messages)
    if research_question != question:
        generation_messages[-1] = {
            **generation_messages[-1],
            "content": (
                "FOLLOW-UP TO THE ORIGINAL RESEARCH REQUEST. "
                "Use the complete original request below and the retrieved "
                "source packet. Answer every question in the original request "
                "in its original order and numbering, correcting or completing "
                "any earlier incomplete or mistaken answer. Do not omit items "
                "because an earlier reply attempted them. If evidence is missing, "
                "answer stable educational parts and identify current-law evidence gaps.\n\n"
                "ORIGINAL RESEARCH REQUEST:\n"
                + research_question
                + "\n\nFOLLOW-UP INSTRUCTION:\n"
                + question
            ),
        }

    answer, error, model_info = generate(
        generation_messages, context_text, [c["label"] for c in citations]
    )
    if error:
        if model_info.get("failure_kind") == "provider_rate_limited":
            answer = "ARLAW's AI providers are temporarily rate-limited.\n\n" + error
        else:
            answer = "ARLAW could not connect to any configured AI provider.\n\n" + error
    quality_warning = model_info.get("quality_warning")
    if no_sources and not error:
        quality_warning = ("No jurisdiction-matched source was retrieved; this is general, unverified information. "
                           + (quality_warning or "")).strip()
    return {
        "answer": answer,
        "citations": citations,
        "model_connected": error is None,
        "model": model_info,
        "jurisdiction": req.jurisdiction,
        "retrieval_coverage": retrieval_coverage,
        "web_research": {
            "status": "results_retrieved" if web_results else ("failed" if web_error else "unavailable_or_no_results"),
            "provider": "tavily" if web_results else web_research_status().get("provider"),
            "results_count": len(web_results), "error_type": web_error,
            "limitation": web_research_status().get("limitation") if not web_results else None,
        },
        "scope": scope,
        "task": model_info.get("task"),
        "citation_validation": model_info.get("citation_validation"),
        "legal_evidence_assessment": {
            "status": "not_semantically_verified",
            "exact_quote_checker": "available_as_separate_library_function",
            "semantic_proposition_support": False,
            "source_authenticity": False,
            "source_currency": False,
            "legal_correctness": False,
        },
        "quality": model_info.get("quality"),
        "quality_warning": quality_warning,
        "incomplete": model_info.get("incomplete", False),
        "needs_clarification": False,
        "clarification": None,
    }


def _safe_upload_name(original_name: str, suffix: str) -> str:
    # Never persist the client-supplied path or potentially identifying filename.
    digest = hashlib.sha256(os.urandom(32)).hexdigest()[:20]
    return f"{digest}{suffix}"


@app.post("/api/documents")
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    title: str = Form(""),
    jurisdiction: str = Form("IN"),
    source_url: str = Form(""),
    as_of: str = Form(""),
    authority: str = Form("unspecified"),
    language: str = Form("und"),
):
    _rate_limit(request, "upload", UPLOAD_RATE_LIMIT)
    original_name = Path(file.filename or "upload").name
    suffix = Path(original_name).suffix.lower()
    if suffix not in {".txt", ".md", ".pdf"}:
        raise HTTPException(415, "Only .txt, .md and text-based .pdf are supported.")
    jurisdiction = jurisdiction.strip().upper()
    if jurisdiction not in SUPPORTED_JURISDICTIONS:
        raise HTTPException(422, "Unsupported jurisdiction code. Select a code from /api/jurisdictions.")
    if source_url.strip():
        parsed = urlparse(source_url.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise HTTPException(422, "Source URL must be an absolute HTTP or HTTPS URL.")
    raw = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, f"Maximum upload size is {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.")
    if not raw:
        raise HTTPException(400, "The uploaded file is empty.")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw), strict=True)
            if reader.is_encrypted:
                raise HTTPException(400, "Password-protected PDFs are not supported.")
            if len(reader.pages) > MAX_PDF_PAGES:
                raise HTTPException(413, f"PDFs are limited to {MAX_PDF_PAGES} pages.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(400, "Could not safely extract text from this PDF.")
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(400, "Text uploads must use UTF-8 encoding.")
    if len(text.strip()) < 40:
        raise HTTPException(400, "Too little extractable text. Scanned PDFs need OCR before upload.")
    if len(text) > 5_000_000:
        raise HTTPException(413, "Extracted document text exceeds the 5 MB indexing limit.")
    safe_name = _safe_upload_name(original_name, suffix)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / safe_name).write_bytes(raw)
    result = add_source(
        title.strip()[:240] or (Path(original_name).stem[:200] or "Uploaded document"),
        text,
        jurisdiction,
        source_url.strip(),
        as_of.strip()[:40],
        safe_name,
        authority.strip()[:40],
        language.strip()[:20],
    )
    return {"message": "Indexed locally", "file": safe_name, **result}


@app.get("/api/sources")
def sources():
    return {"sources": list_sources()}
