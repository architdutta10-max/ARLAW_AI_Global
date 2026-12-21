# ARLAW AI Global

**A legal and economic justice assistant.** Version 5.5.1.

[Live app](https://arlaw-ai-global.onrender.com) · [Health](https://arlaw-ai-global.onrender.com/api/health) · [Version history](docs/HISTORY.md)

## What it helps with

- Law and rights in any country, with India as the default jurisdiction.
- Criminal justice: policing, courts, sentencing, prisons, juvenile and restorative justice, victims’ rights and criminology.
- Economics, finance, governance and public policy.
- Real-life problems, such as disability rights in admissions, with steps, authorities and free legal aid.
- Messages disclosing a killing get a fixed safety answer (emergency number, do not conceal, get a lawyer), even if no AI provider is available. It matches common phrasings only.

- A starter library of curated summaries: Indian fundamental rights and duties, core Indian laws, and major international human rights, humanitarian and refugee instruments. It is not every law.

- Study mentor mode: Part-by-Part Constitution of India revision for judiciary, CLAT PG and UPSC Law exams. Type “Next” for the following Part.

- Global jurist mode: structured comparative answers (governing text, legal test, cases, comparison, procedural defences).

- Accuracy protocol: asks the model to label paraphrases, flag unverified citations and list points to check against primary sources.

## Run locally

```bash
git clone https://github.com/architdutta10-max/ARLAW_AI_Global.git
cd ARLAW_AI_Global
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

Then open http://127.0.0.1:8000.

## Settings

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY`, `GEMINI_API_KEY` | AI providers |
| `TAVILY_API_KEY` | Optional live web research |
| `ARLAW_LEGAL_ABSTAIN` | `true` refuses legal questions that have no indexed source; by default they get a labelled general answer |
| `ARLAW_BLOCK_SCIENCE` | On by default: physics, chemistry, biology, astronomy and similar science questions are declined. Questions with a law, justice or economics angle ("Is cloning legal?") are still answered. `false` allows science |
| `ARLAW_UNIVERSAL_MODE` | On by default: questions outside the subjects above are answered too. `false` restores the topic filter |

Never commit API keys.

## Test

```bash
pip install -r requirements-test.txt pytest
python -m pytest -q tests
```

## Limitations

ARLAW is not a law firm or a substitute for a qualified lawyer. Answers can be wrong or out of date, so check official sources. A source citation does not determine whether that source actually supports the generated answer. Conversation history is stored in your browser and is not synchronized to the server or other devices. Automated tests do not constitute a production security audit.

## Creator

Created by **Archit Dutta**: [GitHub](https://github.com/architdutta10-max) · [LinkedIn](https://www.linkedin.com/in/archit-dutta-4522693aa/) · [Instagram](https://www.instagram.com/architdutta17)

## License

[MIT](LICENSE)
