# InterviewPilot AI

Practice interview questions locally using a job description, CV and optional public professional notes. No email or calendar integration.

[Try the fictional demo](https://huggingface.co/spaces/Krishna5T/interview-pilot-ai) · [User guide](docs/guide.md) · [Release guide](docs/deployment.md)

## Your first interview

1. Upload a text-based PDF or DOCX for each document, or paste its text. A ready file needs no additional input. Expand **Review or edit extracted text** to check it.
2. Add optional professional context and choose the interview round. Leave timing off for a topic-only review.
3. Select **Analyze topics**. Review priority labels, supporting excerpts and practice questions. Missing CV evidence is a prompt for preparation, not a judgment of ability.
4. Practice, answer follow-ups and download a report. Clear the session before switching candidates.

## Run locally with Python 3.12

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m unittest
    python -m uvicorn app:app --host 127.0.0.1

Open http://127.0.0.1:8000. Try a role asking for Python, Docker and SQL, a CV mentioning Python, and interviewer notes about SQL. SQL should appear first.

## Repository layout

| Path | Responsibility |
| --- | --- |
| `app.py` | Stable ASGI entry point |
| `backend/` | FastAPI routes, LangGraph orchestration, parsing, research and practice |
| `web/` | Application UI, document controls and browser reporting |
| `demo/` | Static sample site generated from fictional profiles |
| `scripts/` | Demo build, deployment and Git synchronization |
| `tests/` | Python integration tests and Node report tests |
| `docs/` | Usage, privacy and publishing instructions |

## Development

Run `python -m unittest` and `node --test tests/report.test.cjs` from the repository root. Use Python 3.12 and Node 20 or later. Keep personal documents, tokens and reports out of Git. The local server is intended for loopback use. Optional network features and their data boundaries are described in the [guide](docs/guide.md).

[Enable optional browser-based MiniLM matching](docs/guide.md#lite-ai--optional-on-device-matching)
