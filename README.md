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

LangGraph analyzes the CV, job and interviewer notes in parallel. Offline rules recognize 11 technologies, section headings and common experience verbs. Required topics come first, followed by unspecified and preferred ones. Within each group, missing CV evidence and interviewer overlap increase priority. Expand each topic to check the supporting quotes. Rules can misread negation or mixed requirements. Mentions do not establish competence.

### Optional AI

Install Ollama, run `ollama pull qwen2.5:3b` and start the local service. Select local analysis to send CV and job text separately to localhost after basic email and phone masking. This is not full anonymization. Pydantic checks the response schema. Model findings must include a literal skill in a quote found in the document. Review classifications yourself. Invalid replies fall back to rules. The separate extra question checkbox sends only catalog labels and categories to Ollama.

For optional coaching, configure OPENAI_API_KEY in the server environment before starting. Expand the preview after analysis. Each explicit send requests one exercise and one question from OpenAI gpt-4o-mini using only the displayed catalog labels and categories plus a fixed prompt. Charges may apply. Cloud coaching is never a fallback for local errors. Provider tests use mocks.

## Privacy and scope

Use on a trusted local machine only. Raw text goes to the local FastAPI process without database storage. Completed answers stay in this tab until reset or reload. Clear session resets the form. External documentation opens only on click. Keep real inputs outside Git. Automatic source discovery remains future work.

## Publishing

Configure origin and mirror as the two destination Git remotes. Run `bash sync.sh` after reviewing and committing changes on main. It preflights both destinations, pushes the same commit without force, then compares remote hashes. Separate pushes are not atomic. If one fails, fix access and rerun. No automatic background synchronization.

## Import a CV or job description

Select a trusted PDF or DOCX beside either input. The local server extracts text in memory and returns it for review. Edit the text to remove contact details before building your plan. Files are limited to 5 MiB, PDFs to 30 pages, DOCX body XML to 5 MiB and imported text to 40,000 characters per field.

DOCX body paragraphs and table cells are supported. Headers, images and complex layouts may lose information. Unlock encrypted PDFs first. Scans require separate OCR. Keep the server on localhost and only import trusted files.

## Import a public job link

Paste a single public HTTPS vacancy URL and click **Import job**. Review the editable result before building a plan. The site receives the URL including its query and sees the server IP. Avoid signed or personal links. The request sends no CV, browser cookies or interviewer notes.

The importer checks public IPv4 addresses, pins the connection and verifies the site's TLS certificate. It reads up to 2 MiB of uncompressed static HTML on port 443, preferring Schema.org JobPosting JSON-LD. It does not follow redirects, sign in or run JavaScript. For restricted or incomplete results, paste the job text yourself.

## Prepare for an interviewer or panel

Add up to eight labeled interviewer or company sources. Paste professional notes, or explicitly import a direct public HTTPS biography, engineering article or company page. Check identity, attribution and relevance yourself. Import uses the job importer’s network safeguards, sends only the page request, and keeps up to 12,000 characters per page. Editing an excerpt can change its meaning. Citations link to the original page for checking. No background searches or private account access occur.

Select Technical, System design or Behavioral. LangGraph processes reviewed sources locally in parallel with CV and role analysis. A separate persona step maps keyword mentions to reliability, evaluation, scale or impact. Source confidence is a heuristic (low for notes, medium for linked excerpts). It does not measure a person’s intentions or predict actual questions. Priority follows role requirements and CV evidence, then interviewer and company overlap. Related sources guide the scenario, follow-up and self-check. Without recognized themes you get general practice.

Submit an answer to save it in this tab. Changing context and rebuilding skips completed topics by skill, including when you change rounds. Blank answers can return. Restart for a fresh round. Clear session before switching candidates. Self-checks are prompts, not automated scoring.

## Plan a study session

Choose 10–240 minutes before building or replanning. The learning step follows the strategy ranking and assigns at least ten minutes per selected topic. Each block specifies reading, an exercise and a spoken self-check. Remaining topics are listed for later. The times are study budgets, not measured course durations. Checkmarks are local to the current plan.

By default the planner uses a curated documentation catalog and offline exercises. **Check site & find lessons** requests one catalog page and up to two candidate links on that same HTTPS host, using system proxy settings. The site can see the requested paths and connection IP. No candidate data or interviewer notes are submitted. Discovery ranks links by labels and paths, checks for readable HTML and skips redirects. Reachability does not certify accuracy. Unavailable pages leave the offline task intact. Topics outside the catalog use practice prompts.

## Adaptive interview

Submit an answer (up to 4,000 characters) to get a clarification, a deeper question or a topic change. Each topic allows two follow-ups. The browser sends the current exchange and earlier exchanges for this topic to the local FastAPI server. The server stores no transcript. Skip moves on without submitting a draft. Replanning restarts unfinished topics and preserves submitted exchanges in the transcript. Restart clears answers for another attempt.

The default coach looks for detail, perspective-specific terms and measurement cues. It can miss relevant evidence or accept incorrect claims. It does not score competence. For semantic feedback, select the separate local Ollama checkbox. This shares the current topic conversation verbatim with the local model, including any personal details you typed. Model feedback can be wrong. Invalid or unavailable model replies fall back to offline cues. No answers go to cloud coaching.

## Interview report

Finish or skip the remaining topics to see a browser-only report. It groups answers by topic across replans and counts each topic once per cue. Expand a topic to inspect the answer links, excerpts and drills. The next session prioritizes up to three topics with the most missing cues and includes the professional perspective from the question.

Rules detect rationale phrases, short sentence sequences and evidence language. Counts can miss good answers or include unsupported claims. They do not measure technical correctness, hiring readiness or spoken delivery. Unanswered topics are excluded from the counts. Restart or clear the session to remove the report. An optional text download contains answer excerpts and remains on your device after reset. Keep it private.

Run the additional report tests with Node 20 or later using `node --test report.test.cjs`.

## Public sample deployment

[Try InterviewPilot on Hugging Face Spaces](https://huggingface.co/spaces/Krishna5T/interview-pilot-ai). The static demo uses fictional scenarios only. The private FastAPI service, upload forms and free-text answers are excluded. Choices stay in memory. The hosting platform receives normal site traffic. Documentation links open external sites.

Run `python build_demo.py` from the project environment to regenerate the sample branches and copy the report rules. Preview with `python -m http.server 8080 --bind 127.0.0.1 --directory demo`. Review the five files in demo before publishing. Never add real data to the fixtures.

To publish a public static Space from an authorized account, install huggingface_hub separately, run `hf auth login`, confirm the account using `hf auth whoami`, then run `python deploy_demo.py`. This creates or updates interview-pilot-ai under that account. Deployment is manual. To roll back, restore a known good demo folder and repeat publication.
