import os
import re
from pathlib import Path
from typing import TypedDict

import httpx
from fastapi import FastAPI
from documents import router
import webjobs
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
    cv: str = Field(min_length=1, max_length=40000)
    job: str = Field(min_length=1, max_length=40000)
    profile: str = Field(default="", max_length=5000)
    ollama: bool = False


class State(TypedDict, total=False):
    cv: str
    job: str
    profile: str
    ollama: bool
    experience: list[str]
    requirements: list[str]
    interests: list[str]
    plan: list[dict]
    questions: list[str]
    mode: str


def extract(source, target):
    def analyze(state):
        return {target: [skill for skill in DOCS
                         if re.search(r"\b" + skill + r"\b", state[source], re.I)]}
    return analyze


def compare(state):
    rows = [dict(skill=s, mentioned=s in state["experience"],
                 overlap=s in state["interests"], url=DOCS[s])
            for s in state["requirements"]]
    return {"plan": sorted(rows, key=lambda r: (r["mentioned"], not r["overlap"]))}


def recruiter(state):
    questions = []
    for row in state["plan"]:
        skill = row["skill"]
        questions.append(
            f"Describe a decision you made using {skill}. What changed as a result?"
            if row["mentioned"] else
            f"How would you approach a first assignment using {skill}? How would you verify your work?"
        )
    questions.append("Which past project best prepares you for this role, and why?")
    mode = "Offline templates"
    if state["ollama"]:
        # Only pass allowlisted terms to the model.
        prompt = ("Write one concrete recruiter question about a trade-off relevant to "
                  "these job skills, prioritizing shared professional topics. "
                  "Return just the question. " + str(state["plan"][:4]))
        try:
            with httpx.Client(trust_env=False, timeout=45) as client:
                response = client.post("http://127.0.0.1:11434/api/generate", json={
                    "model": "qwen2.5:3b", "stream": False, "prompt": prompt})
                answer = response.raise_for_status().json()["response"].strip()
                if answer:
                    questions.insert(0, answer[:600])
                    mode = "Ollama + offline templates"
                else:
                    mode = "Empty model reply · offline templates"
        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
            mode = "Ollama unavailable · offline templates"
    return {"questions": questions, "mode": mode}


graph = StateGraph(State)
workers = {"resume": ("cv", "experience"), "role": ("job", "requirements"),
           "interviewer": ("profile", "interests")}
for name, fields in workers.items():
    graph.add_node(name, extract(*fields))
    graph.add_edge(START, name)
graph.add_node("compare", compare)
graph.add_node("recruiter", recruiter)
graph.add_edge(list(workers), "compare")
graph.add_edge("compare", "recruiter")
graph.add_edge("recruiter", END)
workflow = graph.compile()
app = FastAPI()
app.include_router(router)
app.include_router(webjobs.router)


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.post("/prepare")
def prepare(data: Inputs):
    result = workflow.invoke(data.model_dump())
    return {key: result[key] for key in ("plan", "questions", "mode")}
