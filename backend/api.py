import os
import re
from pathlib import Path
from typing import TypedDict

import httpx
from fastapi import FastAPI, Request, HTTPException
from backend.analysis_agents import analyze, cloud_payload, coach, Finding
from backend.documents import router
from backend import webjobs
from backend import research
from backend import learning
from backend import interview
from fastapi.responses import FileResponse
from langgraph.graph import START, END, StateGraph
from pydantic import BaseModel, Field

# Disable environment-driven graph tracing for sensitive inputs.
for key in ("LANGCHAIN_TRACING_V2", "LANGSMITH_TRACING", "LANGCHAIN_TRACING"):
    os.environ[key] = "false"

DOCS = {
    "Python": "https://docs.python.org/3/tutorial/",
    "SQL": "https://www.postgresql.org/docs/current/tutorial-sql.html",
    "Docker": "https://docs.docker.com/get-started/",
    "Kubernetes": "https://kubernetes.io/docs/tutorials/",
    "AWS": "https://docs.aws.amazon.com/",
    "FastAPI": "https://fastapi.tiangolo.com/tutorial/",
    "PyTorch": "https://pytorch.org/tutorials/",
    "LangGraph": "https://docs.langchain.com/oss/python/langgraph/overview",
    "RAG": "https://docs.langchain.com/oss/python/langchain/retrieval",
    "React": "https://react.dev/learn",
    "JavaScript": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
}


class Inputs(BaseModel):
    minutes: int | None = Field(default=None, ge=10, le=240, strict=True)
    cv: str = Field(min_length=1, max_length=40000)
    job: str = Field(min_length=1, max_length=40000)
    sources: list[research.Source] = Field(default_factory=list, max_length=8)
    round_type: research.Round = "Technical"
    profile: str = Field(default="", max_length=5000)
    local_analysis: bool = False
    ollama: bool = False


class State(TypedDict, total=False):
    minutes: int | None
    study: dict | None
    cv: str
    job: str
    profile: str
    local_analysis: bool
    experience_mode: str
    requirements_mode: str
    ollama: bool
    experience: list[Finding]
    requirements: list[Finding]
    sources: list[dict]
    round_type: str
    people: list[dict]
    organizations: list[dict]
    perspectives: list[dict]
    cards: list[dict]
    plan: list[dict]
    questions: list[str]
    mode: str


def extract(source, target):
    def run(state):
        items, mode = analyze(state[source], source == "job", DOCS, state["local_analysis"])
        return {target:items, target+"_mode":mode}
    return run


def compare(state):
    cv = {item.skill.casefold():item for item in state["experience"]}
    rows = []
    for req in state["requirements"]:
        skill = req.skill
        hit = cv.get(skill.casefold())
        action = (f"Prepare a concrete example of {skill} and its outcome." if hit else
                  f"Review {skill} and try a small exercise or identify transferable experience.")
        rows.append(dict(skill=skill, mentioned=bool(hit), overlap=False,
                         url=DOCS.get(skill), requirement=req.kind, job_quote=req.quote,
                         evidence=hit.kind if hit else "no CV evidence",
                         cv_quote=hit.quote if hit else "", action=action))
    priority = {"required":0,"unspecified":1,"preferred":2}
    return {"plan": sorted(rows, key=lambda r: (priority[r["requirement"]],r["mentioned"],
                                               not r["overlap"]))}


def recruiter(state):
    cards = state["cards"]
    questions = [card["prompt"] for card in cards]
    mode = "Offline templates"
    if state["ollama"]:
        # Only pass allowlisted terms to the model.
        prompt = ("Write one concrete recruiter question about a trade-off relevant to "
                  "these job skills, prioritizing shared professional topics. "
                  "Return just the question. " + str(cloud_payload(state["plan"], DOCS)[:4]))
        try:
            with httpx.Client(trust_env=False, timeout=45) as client:
                response = client.post("http://127.0.0.1:11434/api/generate", json={
                    "model": "qwen2.5:3b", "stream": False, "prompt": prompt})
                answer = response.raise_for_status().json()["response"].strip()
                if answer:
                    questions.insert(0, answer[:600])
                    cards.insert(0, dict(id="model-question", prompt=answer[:600],
                        angle="General", reason="Local model", refs=[],
                        follow="Which alternative would you test?", rubric="Explain a trade-off."))
                    mode = "Ollama + offline templates"
                else:
                    mode = "Empty model reply · offline templates"
        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
            mode = "Ollama unavailable · offline templates"
    return {"cards": cards, "questions": questions, "mode": mode}


graph = StateGraph(State)
workers = {"resume": ("cv", "experience"), "role": ("job", "requirements")}
for name, fields in workers.items():
    graph.add_node(name, extract(*fields))
    graph.add_edge(START, name)
graph.add_node("compare", compare)
graph.add_node("recruiter", recruiter)
graph.add_edge(list(workers), "compare")
for name, group in [("people","Interviewer"), ("organizations","Company")]:
    graph.add_node(name+"_research", research.researcher(group, name))
    graph.add_edge(START, name+"_research")
graph.add_node("persona", research.persona)
graph.add_edge(["people_research","organizations_research"], "persona")
graph.add_node("strategy", research.strategy)
graph.add_edge(["compare","persona"], "strategy")
graph.add_node("learning", learning.schedule)
graph.add_edge("strategy", "learning")
graph.add_edge("learning", "recruiter")
graph.add_edge("recruiter", END)
workflow = graph.compile()
WEB = Path(__file__).resolve().parents[1] / "web"
app = FastAPI()
app.include_router(router)
app.include_router(webjobs.router)
app.include_router(research.router)
app.include_router(interview.router)


@app.get("/")
def home():
    return FileResponse(WEB / "index.html")


@app.post("/prepare")
def prepare(data: Inputs):
    result = workflow.invoke(data.model_dump())
    return dict(study=result["study"], cards=result["cards"], perspectives=result["perspectives"], plan=result["plan"], questions=result["questions"],
                mode=f'CV · {result["experience_mode"]} / Job · {result["requirements_mode"]} / {result["mode"]}',
                preview=cloud_payload(result["plan"], DOCS))


@app.post("/coach")
def cloud_coach(payload: list[dict], request: Request):
    if request.headers.get("x-confirm-cloud") != "yes" or not 1 <= len(payload) <= len(DOCS):
        raise HTTPException(400, "Review the cloud preview first.")
    for row in payload:
        if (set(row) != {"skill","requirement","evidence"}
                or row.get("skill") not in list(DOCS)
                or row.get("requirement") not in ("required","preferred","unspecified")
                or row.get("evidence") not in ("no CV evidence","experience","project","mention")):
            raise HTTPException(400, "Invalid coaching data.")
    advice = coach(payload)
    if not advice:
        raise HTTPException(503, "Cloud coaching unavailable. Check OPENAI_API_KEY and model access.")
    return advice


@app.post("/lessons/{skill}")
def lessons(skill: str, request: Request):
    if request.headers.get("x-check-lessons") != "1":
        raise HTTPException(400, "Choose a topic to check online.")
    return learning.discover(skill, DOCS)


@app.get("/report.js")
def report_script():
    return FileResponse(WEB / "report.js", media_type="text/javascript")


@app.get("/controls.js")
def controls_script():
    return FileResponse(WEB / "controls.js", media_type="text/javascript")


@app.get("/lite-ui.js")
def lite_script():
    return FileResponse(WEB / "lite-ui.js", media_type="text/javascript")


@app.get("/lite/{name}")
def lite_assets(name: str):
    allowed = {"worker.js", "engine.js", "ort.wasm.min.js", "engine.wasm",
               "model.onnx", "vocab.txt"}
    if name not in allowed or not (WEB / "lite" / name).is_file():
        raise HTTPException(404, "Run bash scripts/setup-lite.sh first.")
    return FileResponse(WEB / "lite" / name, headers={"Cache-Control":"no-store"})
