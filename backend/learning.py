"""Local study planning and explicit, bounded documentation discovery."""
from urllib.parse import urljoin, urlsplit, urldefrag

from bs4 import BeautifulSoup
from fastapi import HTTPException

import httpx
import time


def fetch_document(url, host):
    """Only for hardcoded catalog hosts, never for user-provided links."""
    target = httpx.URL(url)
    if (target.scheme != "https" or target.host != host or target.userinfo
            or target.port not in (443, None) or target.query):
        raise ValueError
    with httpx.stream("GET", target, timeout=6, follow_redirects=False,
                      headers={"Accept-Encoding":"identity"}) as response:
        if (response.status_code != 200 or
                response.headers.get("content-type","").split(";")[0] != "text/html"
                or response.headers.get("content-encoding","identity") != "identity"):
            raise ValueError
        deadline = time.monotonic() + 15
        body = bytearray()
        for part in response.iter_raw():
            if len(body)+len(part)>2*1024*1024 or time.monotonic()>deadline:
                raise ValueError
            body.extend(part)
        return bytes(body)

EXERCISES = {
    "Python": "Write a generator that processes a file in bounded memory.",
    "SQL": "Join orders to customers and explain how you handle missing orders.",
    "Docker": "Sketch a multi-stage build and identify what stays in the final image.",
    "Kubernetes": "Compare readiness and liveness probes for a slow service.",
    "AWS": "Diagram a resilient deployment and identify the biggest cost driver.",
    "FastAPI": "Define a typed request and test a validation failure.",
    "PyTorch": "Compare training and evaluation behavior with dropout enabled.",
    "LangGraph": "Draw a parallel graph and show where the branches join.",
    "RAG": "Design a test that separates retrieval errors from generation errors.",
    "React": "Move shared state to a parent and explain which children rerender.",
    "JavaScript": "Predict the order of promise callbacks and timers in a short example.",
}


def schedule(state):
    minutes = state["minutes"]
    if minutes is None:
        return {"study": None}
    rows = state["plan"]
    cards = {card["id"]: card for card in state["cards"]}
    # Reserve at least ten minutes per topic. Leave overflow topics visible.
    chosen = rows[:max(1, minutes // 10)]
    blocks = []
    for i, row in enumerate(chosen):
        skill = row["skill"]
        card = cards[skill]
        reasons = [row["requirement"], row["evidence"]]
        if row["overlap"]:
            reasons.append("interviewer overlap")
        if row["company"]:
            reasons.append("company overlap")
        reasons.append(card["angle"])
        blocks.append(dict(topic=skill, reason=" · ".join(reasons), url=row["url"],
                           exercise=EXERCISES.get(skill, row["action"]),
                           review=card["follow"], rubric=card["rubric"]))
    if not blocks:
        card = state["cards"][-1]
        blocks.append(dict(topic="Project rehearsal", reason=card["angle"], url=None,
                           exercise=card["prompt"], review=card["follow"], rubric=card["rubric"]))
    # Earlier priorities get the remainder. Avoid implying an entire course fits.
    duration, extra = divmod(minutes, len(blocks))
    for i, block in enumerate(blocks):
        total = duration + int(i < extra)
        block.update(minutes=total, reading=total // 3 if block["url"] else 0,
                     rehearsal=max(2, total // 4))
    return {"study": dict(blocks=blocks, deferred=[r["skill"] for r in rows[len(chosen):]])}


def discover(skill, catalog):
    """Check a catalog page and up to two promising lessons on its own host."""
    if skill not in catalog:
        raise HTTPException(400, "Choose a catalog topic.")
    root = catalog[skill]
    host = urlsplit(root).netloc

    def read(url):
        page = BeautifulSoup(fetch_document(url, host), "html.parser")
        if len(page.get_text(" ", strip=True)) < 100:
            raise ValueError
        return page

    try:
        page = read(root)
    except Exception:
        return {"available": False, "lessons": []}
    candidates = {}
    content = page.select_one("main, [role=main], article") or page
    for link in content.select("a[href]"):
        title = link.get_text(" ", strip=True)[:120]
        try:
            url = urldefrag(urljoin(root, link["href"])).url
            parts = urlsplit(url)
        except ValueError:
            continue
        if (parts.scheme != "https" or parts.netloc != host or parts.query
                or url == root or len(url)>512 or len(title)<4 or "\\" in url):
            continue
        words = ("tutorial", "example", "guide", "quickstart", "learn", "getting started",
                 "introduction", "fundamentals", skill.lower())
        score = sum(term in title.lower() for term in words) + int(parts.path.startswith(urlsplit(root).path.rstrip("/") + "/"))
        if score:
            candidates[url] = (score, title)
    lessons = []
    for url in sorted(candidates, key=lambda u: -candidates[u][0])[:2]:
        try:
            lesson = read(url)
            heading = lesson.find("h1") or lesson.title
            title = heading.get_text(" ", strip=True).rstrip(" ¶")[:120] if heading else candidates[url][1]
            lessons.append(dict(title=title, url=url))
        except Exception:
            continue
    return {"available": True, "lessons": lessons}
