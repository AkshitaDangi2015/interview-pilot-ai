"""Reviewed public sources and transparent practice hypotheses."""
import re
from typing import Literal

from bs4 import BeautifulSoup
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, HttpUrl

from backend import webjobs
from backend.analysis_agents import contains

router = APIRouter()
Round = Literal["Technical", "System design", "Behavioral"]


class Source(BaseModel):
    group: Literal["Interviewer", "Company"]
    label: str = Field(max_length=80)
    text: str = Field(max_length=12000)
    url: HttpUrl | None = None


class Link(BaseModel):
    url: str = Field(max_length=4096)


@router.post("/research")
def read_page(data: Link, request: Request):
    if request.headers.get("x-research") != "1":
        raise HTTPException(400, "Import a source explicitly.")
    try:
        page = BeautifulSoup(webjobs.fetch(data.url.strip()), "html.parser")
        for tag in page.select("script,style,nav,footer,aside,form,iframe,noscript,svg,[hidden]"):
            tag.decompose()
        body = page.select_one("article,main,[role=main]") or page.body or page
        text = body.get_text("\n", strip=True)
        if len(text) < 40:
            raise ValueError
        return JSONResponse({"text": text[:12000], "shortened":len(text)>12000},
                            headers={"Cache-Control":"no-store"})
    except Exception:
        raise HTTPException(422, "Use a direct public HTTPS page or paste professional notes.") from None


# A professional topic suggests a practice exercise, never a personality trait.
ANGLES = {
    "Reliability": (r"mlops|kubernetes|reliability|monitoring|incident|observability|docker",
                    "How would you detect a failure and recover safely?",
                    "Name a failure signal, a threshold and a recovery step."),
    "Evaluation": (r"research|evaluation|experiment[s]?|benchmark[s]?|publications?",
                   "How would you test the result against a baseline?",
                   "Specify a baseline, a metric and a possible confounder."),
    "Scale": (r"distributed|scalability|throughput|latency|infrastructure",
              "What would break first at ten times the load?",
              "Estimate capacity and explain a measurable bottleneck."),
    "Impact": (r"leadership|manager|product|stakeholders?|roadmap",
               "How would you explain the trade-off to a stakeholder?",
               "Connect a decision to an outcome and a stakeholder."),
}


def researcher(group, key):
    def run(state):
        sources = [s for s in state["sources"] if s["group"] == group]
        if group == "Interviewer" and state["profile"].strip():
            sources.append(dict(text=state["profile"], label="Interviewer notes", group=group, url=None))
        records = []
        for source in sources:
            text = source["text"]
            matches = []
            for name, (pattern, _, _) in ANGLES.items():
                m = re.search(r"\b(" + pattern + r")\b", text, re.I)
                if m:
                    matches.append(dict(angle=name, quote=text[max(0,m.start()-65):m.end()+65]))
            records.append(dict(**source, matches=matches))
        return {key: records}
    return run


def persona(state):
    perspectives = []
    for source in state["people"] + state["organizations"]:
        for match in source["matches"]:
            perspectives.append(dict(group=source["group"], **match, label=source["label"], url=source["url"],
                                     confidence="medium" if source["url"] else "low"))
    return {"perspectives": perspectives}


def strategy(state):
    rows = state["plan"]
    people = state["people"]
    companies = state["organizations"]
    for row in rows:
        row["overlap"] = any(contains(s["text"], row["skill"]) for s in people)
        row["company"] = any(contains(s["text"], row["skill"]) for s in companies)
    priority = {"required":0,"unspecified":1,"preferred":2}
    rows.sort(key=lambda r:(priority[r["requirement"]],r["mentioned"],
                            -2*int(r["overlap"])-int(r["company"])))
    cards = []
    topics = rows + [None]
    for i, row in enumerate(topics):
        skill = row["skill"] if row else "your strongest relevant project"
        sources = people + companies
        related = [s for s in sources if row and contains(s["text"], skill)]
        candidates = [s for s in related if s["matches"]] or [s for s in sources if s["matches"]]
        source = candidates[i % len(candidates)] if candidates else None
        options = [p for p in state["perspectives"] if source and p["label"] == source["label"] and p["url"] == source["url"] and p["group"] == source["group"]]
        match = options[i % len(options)] if options else None
        angle = match["angle"] if match else "General"
        follow, rubric = ANGLES.get(angle, ("", "What alternative did you consider?",
                                            "Explain your decision and how you checked the outcome."))[1:]
        prompt = {
            "Technical": f"Walk me through a decision involving {skill}." if not row or row["mentioned"]
                         else f"How would you tackle a first assignment using {skill}?",
            "System design": f"Design a production service involving {skill}. What constraints matter?",
            "Behavioral": f"Tell me about a team challenge related to {skill} or a similar project.",
        }[state["round_type"]]
        if match:
            framing = {"Reliability":"Consider a production outage.",
                       "Evaluation":"Imagine a reviewer challenges your results.",
                       "Scale":"Assume demand has grown tenfold.",
                       "Impact":"Imagine presenting to a product lead."}
            prompt = framing[angle] + " " + prompt
        refs = []
        for item in sources:
            hit = contains(item["text"], skill) if row else None
            if hit:
                refs.append(dict(label=item["label"],url=item["url"],
                                 quote=item["text"][max(0,hit.start()-55):hit.end()+55]))
        if match:
            refs.append(dict(label=source["label"],url=source["url"],quote=match["quote"]))
        cards.append(dict(id=skill, angle=angle, follow=follow, rubric=rubric, refs=refs,
                          prompt=prompt, reason=(row["requirement"]+" · "+row["evidence"])
                          if row else "Project discussion"))
    return {"cards":cards,"plan":rows}
