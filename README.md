# InterviewPilot AI

Practice interview questions locally using a pasted job description, CV and optional public professional notes. No email or calendar integration.

## Run locally with Python 3.12

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m unittest
    python -m uvicorn app:app --host 127.0.0.1

Open http://127.0.0.1:8000. Try a role asking for Python, Docker and SQL, a CV mentioning Python, and interviewer notes about SQL. SQL should appear first.

## How it works

LangGraph runs three parallel keyword extractors, joins their results and prioritizes job terms absent from the CV, breaking ties by overlap with interviewer notes. The catalog in app.py covers 11 technologies. Matches include negations and do not establish competence. Documentation links are curated. Questions are practice prompts, not predictions.

The default uses templates. For an optional extra question, install Ollama, run `ollama pull qwen2.5:3b`, start Ollama locally and check the box. Only catalog entries and match flags go to the local model. Tests simulate its response.

## Privacy and scope

Use on a trusted local machine only. Raw text goes to the local FastAPI process without database storage. Answers stay in the page and clear on advance. Clear session resets the form. External documentation opens only on click. Keep real inputs outside Git. Automatic public research, document uploads, cloud models and answer evaluation are future work.

## Publishing

Configure origin and mirror as the two destination Git remotes. Run `bash sync.sh` after reviewing and committing changes on main. It preflights both destinations, pushes the same commit without force, then compares remote hashes. Separate pushes are not atomic. If one fails, fix access and rerun. No automatic background synchronization.
