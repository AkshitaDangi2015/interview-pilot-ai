"""Read text from trusted local documents without storing uploaded files."""
from io import BytesIO
from zipfile import ZipFile

from defusedxml.ElementTree import fromstring
from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pypdf import PdfReader

router = APIRouter()
LIMIT = 5 * 1024 * 1024
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def parse(data):
    stream = BytesIO(data)
    if data.startswith(b"%PDF-"):
        pdf = PdfReader(stream)
        if pdf.is_encrypted:
            raise HTTPException(422, "Unlock the PDF before importing.")
        if len(pdf.pages) > 30:
            raise HTTPException(413, "Choose a PDF with at most 30 pages.")
        parts = (page.extract_text() for page in pdf.pages)
    elif data.startswith(b"PK"):
        with ZipFile(stream) as archive:
            with archive.open("word/document.xml") as file:
                xml = file.read(LIMIT + 1)
        if len(xml) > LIMIT:
            raise HTTPException(413, "The expanded document is too large.")
        root = fromstring(xml, forbid_dtd=True)
        parts = ("".join(t.text or "" for t in p.iter(WORD + "t"))
                 for p in root.iter(WORD + "p"))
    else:
        raise HTTPException(415, "Choose a PDF or DOCX file.")
    text = ""
    for part in parts:
        if part.strip():
            text += part.strip() + "\n"
        if len(text) > 40001:
            raise HTTPException(413, "Paste an excerpt of up to 40,000 characters.")
    if not text:
        raise HTTPException(422, "No readable text. Paste text or use OCR first.")
    return text.strip()


@router.post("/extract")
async def extract(request: Request):
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > LIMIT:
            raise HTTPException(413, "Choose a file up to 5 MiB.")
        data.extend(chunk)
    try:
        text = await run_in_threadpool(parse, data)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "Cannot read this file. Try pasting the text.") from None
    return JSONResponse({"text": text}, headers={"Cache-Control": "no-store"})
