"""One explicit public HTTPS request. Never send local documents or cookies."""
import json
import socket
import time
from ipaddress import ip_address

import httpx
from bs4 import BeautifulSoup
from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

router = APIRouter()
LIMIT = 2 * 1024 * 1024
FALLBACK = "Could not read a public job posting. Paste the description instead."


def fetch(raw):
    url = httpx.URL(raw)
    if (url.scheme != "https" or not url.host or url.userinfo
            or url.port not in (443, None) or "%" in url.host):
        raise HTTPException(400, "Use a public HTTPS link without credentials.")
    host = url.raw_host.decode("ascii")
    addresses = [ip_address(row[4][0]) for row in
                 socket.getaddrinfo(host, 443, socket.AF_INET, socket.SOCK_STREAM)]
    if not addresses or any(not ip.is_global or ip.is_multicast or ip.is_reserved
                            or ip in (ip_address("192.0.0.8"), ip_address("192.0.0.170"),
                                      ip_address("192.0.0.171")) for ip in addresses):
        raise HTTPException(400, "Only public job sites are supported.")
    # Pin the checked IP while verifying TLS against the original hostname.
    pinned = url.copy_with(host=str(addresses[0]))
    deadline = time.monotonic() + 15
    with httpx.Client(timeout=6, trust_env=False, follow_redirects=False) as client:
        with client.stream("GET", pinned, headers={"Host": host, "Accept-Encoding": "identity"},
                           extensions={"sni_hostname": host}) as response:
            if response.is_redirect:
                raise HTTPException(422, "Redirect detected. Paste the final job page URL.")
            if (response.status_code != 200 or
                    response.headers.get("content-type", "").split(";")[0].lower() != "text/html"
                    or response.headers.get("content-encoding", "identity") != "identity"):
                raise HTTPException(422, FALLBACK)
            data = bytearray()
            for chunk in response.iter_raw():
                if len(data) + len(chunk) > LIMIT or time.monotonic() > deadline:
                    raise HTTPException(413, "Page too large or slow. Paste the description.")
                data.extend(chunk)
            return bytes(data)


def postings(obj):
    if isinstance(obj, list):
        for item in obj:
            yield from postings(item)
    elif isinstance(obj, dict):
        if "JobPosting" in str(obj.get("@type", "")) and obj.get("description"):
            yield obj
        for key in ("@graph", "mainEntity", "itemListElement", "item"):
            yield from postings(obj.get(key))


def flatten(value):
    if isinstance(value, dict):
        return " ".join(flatten(v) for k, v in value.items() if not k.startswith("@"))
    if isinstance(value, list):
        return ", ".join(map(flatten, value))
    return BeautifulSoup(str(value), "html.parser").get_text(" ", strip=True)


def extract(html):
    soup = BeautifulSoup(html, "html.parser")
    jobs = []
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            jobs.extend(postings(json.loads(script.string or "")))
        except json.JSONDecodeError:
            continue
    if len(jobs) > 1:
        raise HTTPException(422, "Open a single vacancy and paste its URL.")
    if jobs:
        fields = ("title", "hiringOrganization", "jobLocation", "jobLocationType",
                  "employmentType", "baseSalary", "description", "responsibilities",
                  "qualifications", "experienceRequirements", "skills")
        text = "\n".join(f"{key}: {flatten(jobs[0][key])}" for key in fields if jobs[0].get(key))
    else:
        for tag in soup.select("script,style,nav,footer,aside,form,iframe,noscript,svg,[hidden]"):
            tag.decompose()
        body = soup.select_one("#job-description, .job-description, [itemprop=description]") or soup.select_one("article,main,[role=main]") or soup.body or soup
        text = body.get_text("\n", strip=True)
        if len(text) < 100:
            raise HTTPException(422, FALLBACK)
    if len(text) > 40000:
        raise HTTPException(413, "Paste an excerpt up to 40,000 characters.")
    return text


@router.post("/job-url")
async def import_url(request: Request):
    if request.headers.get("x-job-import") != "1":
        raise HTTPException(400, "Use the import button.")
    try:
        raw = (await request.json())["url"]
        if not isinstance(raw, str) or len(raw) > 4096:
            raise ValueError
        text = await run_in_threadpool(lambda: extract(fetch(raw.strip())))
    except HTTPException:
        raise
    except (ValueError, KeyError, TypeError, OSError, httpx.HTTPError, httpx.InvalidURL, RecursionError):
        raise HTTPException(422, FALLBACK) from None
    return JSONResponse({"text": text}, headers={"Cache-Control": "no-store"})
