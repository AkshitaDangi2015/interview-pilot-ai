# InterviewPilot AI

Practice interview questions locally using a job description, CV and optional public professional notes. No email or calendar integration.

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

Use on a trusted local machine only. Raw text goes to the local FastAPI process without database storage. Answers stay in the page and clear on advance. Clear session resets the form. External documentation opens only on click. Keep real inputs outside Git. Automatic public research, cloud models and answer evaluation are future work.

## Publishing

Configure origin and mirror as the two destination Git remotes. Run `bash sync.sh` after reviewing and committing changes on main. It preflights both destinations, pushes the same commit without force, then compares remote hashes. Separate pushes are not atomic. If one fails, fix access and rerun. No automatic background synchronization.

## Import a CV or job description

Select a trusted PDF or DOCX beside either input. The local server extracts text in memory and returns it for review. Edit the text to remove contact details before building your plan. Files are limited to 5 MiB, PDFs to 30 pages, DOCX body XML to 5 MiB and imported text to 40,000 characters per field.

DOCX body paragraphs and table cells are supported. Headers, images and complex layouts may lose information. Unlock encrypted PDFs first. Scans require separate OCR. Keep the server on localhost and only import trusted files.

## Import a public job link

Paste a single public HTTPS vacancy URL and click **Import job**. Review the editable result before building a plan. The site receives the URL including its query and sees the server IP. Avoid signed or personal links. The request sends no CV, browser cookies or interviewer notes.

The importer checks public IPv4 addresses, pins the connection and verifies the site's TLS certificate. It reads up to 2 MiB of uncompressed static HTML on port 443, preferring Schema.org JobPosting JSON-LD. It does not follow redirects, sign in or run JavaScript. For restricted or incomplete results, paste the job text yourself.
