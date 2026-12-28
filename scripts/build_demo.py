"""Generate a static demo exclusively from fictional fixtures."""
import json
from pathlib import Path
from shutil import copyfile

from backend.api import Inputs, prepare
from backend.interview import Turn, respond

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo"
CASES = [
    ("Data analyst", "Mira", "Built Python dashboards for a transit project.",
     "Required SQL and Python.", "Researcher specializing in SQL evaluation.", "baseline", "reporting"),
    ("Platform engineer", "Alex", "Deployed Docker images for a ticketing service.",
     "Required Kubernetes and Docker.", "Reliability engineer working on Kubernetes monitoring.", "rollback", "deployment"),
    ("ML engineer", "Sam", "Built PyTorch models for product search.",
     "Required FastAPI and PyTorch.", "Distributed infrastructure and FastAPI latency.", "latency", "inference"),
]


def tree(card, question, answers, history=()):
    choices = []
    for answer in answers:
        turn = Turn(topic=card["id"], angle=card["angle"], question=question,
                    answer=answer, history=list(history))
        decision = respond(turn)
        previous = (*history, dict(question=question, answer=answer))
        child = None
        if decision["action"] != "advance":
            child = tree(card, decision["question"], [a for a in answers if a != answer], previous)
        choices.append(dict(answer=answer, action=decision["action"],
                            feedback=decision["feedback"], child=child))
    return dict(question=question, choices=choices)


def scenario(role, name, cv, job, profile, cue, context):
    result = prepare(Inputs(cv=cv, job=job, profile=profile, minutes=40))
    cards = []
    for card in result["cards"][:2]:
        skill = card["id"]
        strong = {
            "baseline": f"I tested the {skill} change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
            "rollback": f"I staged the {skill} change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
            "latency": f"I load tested the {skill} service because search needs low latency. I measured p95 response time at 180 ms.",
        }[cue]
        answers = [f"I would try {skill} first.",
                   f"I would start with a small {context} prototype using {skill} because it lets us compare options before committing.",
                   strong]
        if cards:
            answers.reverse()
        cards.append(dict(skill=skill, angle=card["angle"], rubric=card["rubric"],
                          root=tree(card, card["prompt"], answers)))
    return dict(name=name, role=role, cv=cv, job=job, profile=profile, cards=cards,
                study=result["study"]["blocks"])


if __name__ == "__main__":
    data = [scenario(*case) for case in CASES]
    (OUT / "cases.js").write_text("const cases = " + json.dumps(data, indent=2) + ";\n")
    copyfile(ROOT / "web" / "report.js", OUT / "report.js")
