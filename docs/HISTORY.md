# ARLAW AI Global — Global Research and Answer Completeness Update

## Version 5.0: legal and economic justice assistant

Answers real-life problems such as disability rights in admissions, with steps, authorities, financial help and free legal aid. Created by Archit Dutta: [GitHub](https://github.com/architdutta10-max).

## Criminal justice coverage

ARLAW answers questions on policing, courts, sentencing, prisons, parole, juvenile and restorative justice, victims’ rights, forensics and criminology, alongside law and economics, for any country.

## v4.0.8 CI fixes

- Keeps retrieved evidence within the prompt-size budget when system guidance grows.
- Checks Gemini success using the HTTP status code.
- Retains the PDF-topic coverage and source improvements from v4.0.7.

## v4.0.7 PDF-topic coverage and source expansion

- Adds research-method scope and retrieval for evidence, citation quality, source disagreement, confidence intervals, causation, current-law checks, and location-dependent questions.
- Adds official NCERT, NIST, United Nations, India Code, Constitution of India, and Supreme Court document references.
- Clarifies the distinct roles of C.O. 272 and C.O. 273 and the Supreme Court’s invalidation of the Article 367 substitution while upholding the separate constitutional actions.

## v4.0.6 Gemini model failover

- Retries short Gemini 429/500/503 overload windows, then tries configured alternate Gemini models before moving to the next provider.
- Configures `gemini-3.1-flash-lite` and `gemini-3.8-flash` as secondary Gemini models on Render.
- Updates the backend release version to 4.0.6.
- Provider failover is best-effort: exhausted project quota or an outage affecting every configured model still requires provider capacity or another working provider.

## v4.0.5 Article 370 correction guard

- Detects C.O. 273 mislabeled as the Constitution (Application to Jammu and Kashmir) Order, which is C.O. 272.
- Detects answers claiming the Supreme Court held that Jammu and Kashmir retained internal sovereignty, then retries against the supplied judgment.
- Adds regression cases using the exact title error and sovereignty reversal from the latest answer sample.
- Verification: 501 automated tests pass; application and test modules compile; `git diff --check` passes.

These checks trigger a correction attempt; they do not independently certify legal claims.

## v4.0.4 Answer quality refinement

- Detects when the model wrongly says a complete numbered question is truncated and retries with the full question in view.
- Adds a targeted evidence-aware check to keep the 5 August C.O. 272 Application Order distinct from the 6 August C.O. 273 declaration.
- Keeps the global law, economics, politics and international-affairs scope and the v4.0.3 parsing and completeness fixes.
- Verification: 498 automated tests pass; application and test modules compile; `git diff --check` passes.

The safeguards trigger a retry and flag a remaining known instrument conflation; they do not certify every answer as correct.

## v4.0.3 Global scope and completeness patch

- Expands the intended subject scope to law, economics, politics, governance and international affairs worldwide.
- Improves extraction of numbered questions copied from documents, including zero-width characters and numbering restarted under topic headings.
- Follow-up replies are instructed to answer the complete original question set, preserving headings, order and numbering.
- Stable educational definitions can be answered as clearly labeled, unverified background when retrieval does not find a supporting source. Current legal conclusions and high-risk details remain evidence-dependent.
- Reduces avoidable refusals for basic constitutional-law questions while keeping current and case-specific legal research source-conscious.
- Adds regression coverage for the reported failures and expanded scope.
- Verification: 494 automated tests pass; application and test modules compile; `git diff --check` passes.

These changes improve routing and completeness; they cannot guarantee a correct answer to every possible question. Current legal rules and live political facts require current, reliable sources.

## Citation and response-completeness safeguards

- If a response cites a source label that retrieval did not provide, ARLAW retries once with the actual available-label set.
- If the retry still uses an unavailable label, the app marks it as an unverified citation and exposes that in response metadata.
- This guard prevents fabricated retrieval references from appearing valid; it does not establish semantic source support or legal correctness.
- For multi-question requests, ARLAW checks the returned question-number sequence, retries once when items are omitted or misnumbered, and warns when the retry remains incomplete.
- Scope routing recognizes plain-language constitutional-law and economics/statistics questions as well as domain keywords; unrelated requests remain outside scope.

## v4.0.2 Follow-up Reliability Patch

This maintenance update improves multi-question research follow-ups.

### Improvements
- Reuses the original research request when processing continuation instructions.
- Aligns follow-up retrieval and model generation with the original question set.
- Instructs the model to preserve all question numbering and answer the complete original set, correcting earlier omissions.
- Separates stable educational background from current legal claims requiring primary-source support.
- Preserves the existing jurisdiction-aware retrieval and source-evidence workflow.

### Verification
- Project test suite: 484 tests passed.
- Application Python compilation: passed.
- Git whitespace validation: passed.

### Important limitations
Citation-label validation does not independently establish semantic claim support, source authenticity, current legal validity, or legal correctness. Official primary sources should be checked before relying on legal conclusions.

---

﻿<!-- ARLAW-4.0.2-RELEASE-SECTION -->

# ARLAW AI Global - Version 4.0.2

## Release verification — 12 December 2026

The v4.0.2 knowledge and evidence-routing update includes:

- Unique internal section identifiers for multi-section research requests.
- Evidence association and citation coverage based on section identifiers rather than repeated visible question numbers.
- Improved economics routing for legal maximum price, price ceilings, minimum wages and wage floors.
- Preservation of legal routing for explicit statutory and Labour Code questions.
- Regression tests for repeated question numbering and economics/legal routing.

Local verification on Python 3.11:
- **484 automated tests passed.**
- Python application and test compilation passed.
- Git whitespace validation passed.

These results establish automated test coverage, not legal accuracy, source completeness, security or production deployment. Important legal propositions must be checked against current authoritative primary sources.

---


**Specialised legal, economic, judicial, governance and public-policy research assistant.**

## What's new in 4.0.0

- Strict purpose-scope gate for designated professional research and workflows.
- Shared external web-research gateway before conversational model-provider selection.
- Groq, Gemini and Ollama receive the same assembled local and external source packet.
- India is the default jurisdiction; relevant international and comparative research is supported.
- Research status is exposed at `/api/research/status`.

## Latest verified routing update ? 2026-12-11

- Added dedicated economics-specialist routing for core microeconomics and macroeconomics questions.
- Added 11 curated economics knowledge records covering consumer theory, market interventions, Indian economic reforms, planning, employment, sustainability and statistics.
- Corrected classification of the law of demand and law of supply.
- Preserved legal-research priority when economics terminology appears alongside an explicit Act, statute, court or other legal reference.
- Expanded economics and finance routing regression coverage.
- Local verification: Python 3.11 compilation passed; the complete automated test suite passed (404 tests); legal/economics precedence regressions passed (9 tests); economics expansion tests passed (62 tests).

These test results verify the behaviours covered by the automated suite. They do not certify legal accuracy, source completeness, security or production readiness.

## Web research configuration

Set `TAVILY_API_KEY` in the deployment environment. `ARLAW_WEB_RESEARCH_ENABLED` defaults to `true`; set it to `false` to disable external search. Without the key, the application reports that live web research is unavailable and does not pretend to have searched. Search results are unverified research leads, not proof of source authority, authenticity, legal support or current validity.

## Limitations

A shared prompt and source packet do not guarantee identical model answers or legal accuracy. Citation-label validation is not semantic claim verification. Legal accuracy, source authenticity, source currency, production readiness and security are not certified. Verify important propositions against current official primary sources and obtain qualified professional review.

---

<!-- ARLAW-3.5.1-RELEASE-SECTION -->

# ARLAW AI Global - Version 3.5.1

**An AI-powered platform for legal research, economic understanding and judicial information.**

Release status: Release candidate prepared; production deployment is subject to successful merge and Render health verification.

## What's new in 3.5.1

- Improved statute-scoped retrieval for explicitly named Indian legislation.
- Added regression coverage to prevent same-numbered provisions from unrelated statutes appearing in named-statute searches.
- Refreshed official full-text BNS and Indian Contract Act corpus in the local audit database.
- Corrected same-day evidence review date handling in the legal release gate.
- Expanded automated regression coverage.

## Verification

- Automated test suite: 182 passed in the local audit environment.
- Python compilation: passed.
- Git diff whitespace check: passed.
- Local database retrieval checks: 4 of 4 passed for BNS Sections 303 and 308 and Contract Act Sections 10 and 11.

These checks do not certify overall legal accuracy, legal completeness, semantic citation support, production readiness or security.

## Production and legal limitations

The platform provides legal research and workflow assistance. It is not a law firm, court system or substitute for advice from a qualified lawyer. It does not make judicial decisions.

Legal accuracy, production readiness and security are not certified.

- Live application: https://arlaw-ai-global.onrender.com
- GitHub repository: https://github.com/architdutta10-max/ARLAW_AI_Global
- Health: https://arlaw-ai-global.onrender.com/api/health
- Model health: https://arlaw-ai-global.onrender.com/api/health/model

---
# ARLAW AI Global

**Version 3.3.1 — AI-assisted legal information and research platform**

- **Live application:** https://arlaw-ai-global.onrender.com
- **GitHub repository:** https://github.com/architdutta10-max/ARLAW_AI_Global

---

## Overview

ARLAW AI Global is an AI-powered application for exploring legal, civil, and economic topics through a conversational interface. It supports jurisdiction-aware legal information retrieval and statutory research workflows.

The platform is intended for informational and educational use. It is **not a law firm, does not provide legal representation, and is not a substitute for advice from a qualified lawyer**.

## Version 3.3.1 highlights

This release branch contains improvements to:

- Recognition of full statutory names, including the Bharatiya Nyaya Sanhita, 2023.
- Retrieval of relevant statutory provisions, including BNS Sections 303(1) and 303(2).
- Distinguishing statutory definition provisions from punishment provisions.
- Ambiguity handling when a question explicitly identifies the applicable legislation.
- Regression tests for statutory recognition and retrieval behaviour.

**Branch:** `fix/bns-section-retrieval-3.3.1`  
**Commit:** `f639495`

## Project information

| Item | Details |
|---|---|
| Project | ARLAW AI Global |
| Application framework | FastAPI |
| Hosting | Render |
| AI providers | Ollama and Groq are configured in the development environment; availability depends on deployment configuration |
| Current release branch | `fix/bns-section-retrieval-3.3.1` |

## Testing status

The 3.3.1 change set passed:

- Python compilation check.
- Automated test suite: **177 passed**.

Passing automated tests verifies only the behaviours covered by those tests. It does not independently establish legal accuracy, completeness of legal-source coverage, or production readiness.

## Legal-source and production-readiness status

ARLAW AI Global must distinguish verified legal materials from unverified or unavailable sources. It must not fabricate statutory text, quotations, case citations, section numbers, or source references. When authoritative source material is unavailable, the system should disclose that limitation.

Production certification requires, among other things:

- Verified legal-source coverage for supported jurisdictions.
- Frozen benchmarks and independently prepared answer keys.
- Verified persistent hosted storage.
- Independent security audit.
- Qualified human legal review and approval.
- Certified release metadata.

The 3.3.1 branch has **not** been certified as production-ready. The automated test result alone does not satisfy these release requirements.

## Live application

The currently hosted application is available at:

https://arlaw-ai-global.onrender.com

This link refers to the existing hosted service; it does not imply that branch `fix/bns-section-retrieval-3.3.1` has been deployed there.

## Technology

- Python
- FastAPI
- Ollama / Groq model-provider integrations
- Render

Refer to the repository's dependency and deployment configuration for the exact runtime requirements.

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/architdutta10-max/ARLAW_AI_Global.git
cd ARLAW_AI_Global
```

### 2. Create and activate a virtual environment

**Windows Command Prompt:**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

If the repository includes `requirements.txt`, run:

```bash
pip install -r requirements.txt
```

### 4. Configure provider credentials

Configure only the environment variables required by the provider(s) enabled in your deployment. For Groq, set `GROQ_API_KEY`.

**Windows Command Prompt (current session):**

```cmd
set GROQ_API_KEY=your_groq_api_key
```

**macOS / Linux:**

```bash
export GROQ_API_KEY="your_groq_api_key"
```

Never commit API keys, passwords, or other secrets to GitHub. Configure production secrets through the hosting provider's environment settings.

### 5. Start the application

The FastAPI application entry point is `app.main:app`. If Uvicorn is included in the project's dependencies, run:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then open http://127.0.0.1:8000.

If the repository's dependency file or start command differs, follow the configuration included in the checked-out branch.

## Responsible use and legal disclaimer

AI-generated information may be incomplete, outdated, or incorrect. Laws and legal procedures vary by jurisdiction and change over time.

- Verify important information against current official legislation, regulations, and court or government sources.
- Consult a qualified legal professional about a real case, legal rights, deadlines, contracts, or court proceedings.
- Do not rely on generated output as the sole basis for legal, financial, or other high-impact decisions.
- Do not submit confidential, privileged, or sensitive personal information unless you understand and accept the application's data-handling arrangements.

**Using this application does not create a lawyer-client relationship.**

## Contributing

Suggestions, bug reports, and improvements are welcome. Please open an issue in the GitHub repository before proposing substantial changes.

For pull requests:

1. Explain the purpose of the change.
2. Keep API keys and other secrets out of the code.
3. Include relevant testing or reproduction steps.
4. Do not describe the application as legally certified or production-ready unless the required independent evidence and approvals exist.

## Developer

**Archit Dutta**

- **GitHub:** https://github.com/architdutta10-max

## Creator

Created by **Archit Dutta**. [LinkedIn profile](https://www.linkedin.com/in/archit-dutta-4522693aa/)

## Source verification limitations

A source citation does not determine whether that source actually supports the generated answer. Legal citations and retrieved materials must be independently checked against the authoritative statutory text.

## License
This project is licensed under the **MIT License**. See the [LICENSE](../LICENSE) file for details.

## Social links

- LinkedIn: https://www.linkedin.com/in/archit-dutta-4522693aa/
- Instagram: https://www.instagram.com/architdutta17

## Verification, history and security limitations

A source citation does not determine whether that source actually supports the generated answer. Legal citations and retrieved materials must be independently checked against authoritative statutory text.

Conversation history is stored locally in the browser and is not synchronized to the server or other devices.

Automated tests do not constitute a production security audit. Independent security review is required before production certification.


## v3.5.1 ? Legal retrieval reliability

- Corrected source metadata selection in legal knowledge retrieval so
  full-text source filtering can operate as intended.
- Prevented bundled full-statute text from crowding out focused legal
  research sources for unrelated legal queries.
- Retained full-statute retrieval for queries that explicitly identify
  the relevant statute.
- Added regression coverage for legal-source retrieval and ranking.
- Release validation: 182 automated tests passed.


## Deployment runtime

The production deployment targets Python 3.11.9. Changes must pass Python 3.11 compilation and the automated test suite before release.

## Legal-reference clarification and regression coverage

The legal-reference clarification layer is designed to avoid unnecessary
follow-up questions while retaining safeguards against ambiguous provisions.

- Recognises high-confidence Indian constitutional article references when
  India is explicitly identified or the request uses Indian jurisdiction.
- Recognises explicitly named legal instruments without asking the user to
  repeat the instrument name.
- Does not automatically interpret generic section numbers as constitutional
  articles.
- Retains clarification safeguards for ambiguous agenda and resolution
  references.
- Avoids automatic constitutional mapping when the question contains
  non-constitutional context such as limitation periods or filing deadlines.

### Regression tests

The clarification changes are covered by:

- `tests/test_ambiguity.py`
- `tests/test_ambiguity_general.py`
- `tests/test_article_370_clarification.py`

Run the complete test suite using:

```powershell
python -m pytest -q
python -m compileall -q app tests
```

The test client dependency `httpx2` must be installed in the test environment.

## Expanded Finance, Economics and Trade Coverage

ARLAW AI Global supports professional research and educational explanations
across legal, economic, financial, judicial, governance and public-policy
domains.

The financial and economic scope includes:

- Personal finance, corporate finance and financial management.
- Banking, credit, lending, borrowing and monetary institutions.
- Investment, portfolio management, securities and capital markets.
- Stocks, shares, bonds, mutual funds and financial instruments.
- Accounting, bookkeeping, financial statements and auditing support.
- Taxation, income tax, GST and tax-policy research.
- Insurance, pensions, financial risk and risk management.
- Microeconomics, macroeconomics, GDP, inflation and economic growth.
- Fiscal policy, monetary policy, public finance and national income.
- Domestic and international trade, imports, exports and tariffs.
- Trade unions, labour economics, wages and industrial relations.
- Commerce, supply chains and economic development.

Financial questions are classified for the finance specialist workflow.
Legal questions retain legal research and jurisdiction-aware handling.
Questions outside the designated professional scope remain subject to
the existing scope restrictions.

ARLAW provides research and informational assistance. It does not certify
accounts, conduct statutory audits, guarantee investment returns or replace
appropriately qualified professional advice.


---

## ARLAW 5.0 — Premium UI Refresh

ARLAW AI Global introduces a redesigned user interface with a professional
navy-and-gold visual identity.

### Design updates

- Introduced a premium navy-and-gold visual theme.
- Added a custom SVG justice emblem.
- Updated the branding elements across the interface.
- Retained the existing application functionality and workflows.
- Kept the redesign focused on frontend presentation without changing
  backend research or AI-provider logic.

### Technology and architecture

- Frontend: HTML, CSS and JavaScript.
- Backend: Python and FastAPI.
- Production runtime: Python 3.11.9.
- Existing legal, economic, judicial and governance research workflows
  remain part of the application.

### Release validation

The ARLAW 5.0 UI changes were merged into the main GitHub branch through
pull request #12.

Validation results:

- Python compilation: successful.
- Automated tests: 255 passed.
- GitHub Actions: 2/2 checks successful.
- Production logo asset: HTTP 200.
- Production stylesheet: HTTP 200.

**Version clarification:** ARLAW 5.0 identifies the UI redesign.
The backend/API health endpoint continues to report version 4.0.0.
This UI update does not represent a backend version 5.0 release.

ARLAW AI Global remains a research and workflow assistance platform.
Its outputs require independent verification against authoritative sources.

---

## Economics routing reliability update — 10 December 2026

This update improves recognition and routing of core economics questions
without weakening ARLAW's legal-intent classification or legal-source safeguards.

### Economics classification improvements

- Recognises the law of demand and the law of supply as economics topics.
- Improves routing for microeconomics, demand and supply, duopoly, monopoly,
  oligopoly and market structures.
- Recognises market equilibrium, price elasticity, opportunity cost,
  scarcity and factors of production.
- Expands economics and finance topic recognition in the scope and
  specialist-routing logic.

### Legal-routing safeguards

- Questions that independently refer to legislation, statutes, sections,
  courts, judgments or competition law remain routed to legal research.
- References to the Competition Act and Sale of Goods Act are covered by
  regression tests.
- The existing jurisdiction-aware legal retrieval and evidence safeguards
  remain unchanged.

### Verification

- Economics and legal-routing regression checks: 19 passed.
- Targeted test suite: 91 passed.
- Full automated test suite: 294 passed.
- Git whitespace validation: passed.

Run the complete test suite with:

```powershell
python -m pytest -q
```

These results describe the local test environment. They do not independently
certify legal accuracy, production security, or successful deployment.

**Version clarification:** This is a reliability update to the existing
ARLAW 4.0.0 backend/API and ARLAW 5.0 user-interface release. It does not
change the backend/API version number.

## Economics knowledge expansion and retrieval reliability — 10 December 2026

This update expands the bundled research knowledge available to ARLAW AI Global
and improves retrieval of economics topics. It is an incremental update to the
existing ARLAW 4.0.0 backend/API and ARLAW 5.0 user-interface refresh.

### Knowledge coverage added or expanded

- Demand, supply, market equilibrium and price elasticity.
- Market structures, including perfect competition, monopoly,
  monopolistic competition and oligopoly.
- Scarcity, opportunity cost, utility and factors of production.
- Microeconomics and macroeconomics.
- GDP, inflation, deflation, disinflation and stagflation.
- RBI repo-rate transmission and its effects on borrowing, investment
  and aggregate demand.
- Competition Act research, including section 4 and abuse of dominance.
- Constitution Article 370 and the Supreme Court's 2023 judgment.
- Jammu and Kashmir Reorganisation Act, 2019.

### Retrieval reliability

- Treats the instruction word "differentiate" as a retrieval stop word,
  so it does not become an unnecessary mandatory full-text search term.
- Adds regression coverage for economics knowledge retrieval.
- Preserves jurisdiction-aware retrieval and the existing legal
  fail-closed safeguards.
- Does not treat a global economics source as an India-specific legal source.

### Local verification — 10 December 2026

- Targeted retrieval and routing tests: **71 passed**.
- Complete automated test suite: **315 passed**.
- Python compilation: passed.
- Knowledge JSON parsing: passed.
- Git whitespace validation: passed.
- Direct microeconomics/macroeconomics retrieval check: passed.

These are local automated checks. They do not certify legal accuracy,
source completeness, semantic citation support, production security,
or successful deployment.

### Version clarification

This is a knowledge and retrieval reliability update. The backend/API
version remains **4.0.0**. ARLAW 5.0 continues to identify the user-interface
refresh; this update does not declare a backend/API 5.0 release.

The live application is:
https://arlaw-ai-global.onrender.com

The GitHub repository is:
https://github.com/architdutta10-max/ARLAW_AI_Global

## Constitutional and EWS research scope

ARLAW's scope detection recognises constitutional and public-policy research
concerning the Constitution (One Hundred and Third Amendment) Act, 2019,
Economically Weaker Sections (EWS), Articles 15(6) and 16(6), affirmative
action, and reservation policy.

These topics are routed to the appropriate legal-research workflow. Recognition
by the scope classifier does not itself establish the legal answer or add
authorities to the knowledge base. Responses remain subject to jurisdiction-
matched source retrieval and the system's source-grounding and abstention rules.

## Legal source-gate hardening

Legal research requests require retrieved jurisdiction-matched legal knowledge
sources. External web-search results are unverified research leads and cannot
replace those sources or bypass legal abstention. When no matching legal source
is retrieved, ARLAW abstains rather than presenting general web results as legal
authority. General research can continue to use external search results.

Citation-label checks are formatting checks; they do not independently verify
source authenticity, claim support, current validity, or legal correctness.


## Hosted provider reliability

ARLAW AI Global supports hosted AI provider fallback. When a configured
provider is unavailable, the application can attempt the next configured
provider rather than immediately terminating the request.

Hosted provider requests use bounded connection and response timeouts.
Groq rate-limit responses are handled without unnecessary long retry waits,
allowing provider fallback to proceed.

Provider availability remains dependent on valid credentials, provider
quotas, network connectivity, and configured provider order. Application
health does not guarantee that every external provider is available.

Run the automated test suite before release:

```powershell
.\.venv-311\Scripts\python.exe -m pytest -q --ignore=backups
```

## Multi-question retrieval reliability

The research retrieval pipeline now supports sequential numbered-question prompts,
including escaped Markdown numbering and wrapped question text. Multi-question
retrieval preserves up to three sources per question and no longer applies a
global 24-source truncation that could discard evidence for later questions.
Deduplicated evidence retains question-coverage metadata.

Validation: 404 project tests passed using
`pytest -q tests --import-mode=importlib`.


