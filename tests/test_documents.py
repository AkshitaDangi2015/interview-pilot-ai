import unittest
from io import BytesIO
from zipfile import ZipFile

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject as N

from backend.documents import LIMIT, WORD
from tests.test_app import client


def pdf(text=False, locked=False):
    writer = PdfWriter()
    page = writer.add_blank_page(300, 300)
    if text:
        font = DictionaryObject({N("/Type"): N("/Font"), N("/Subtype"): N("/Type1"),
                                 N("/BaseFont"): N("/Helvetica")})
        page[N("/Resources")] = DictionaryObject({
            N("/Font"): DictionaryObject({N("/F1"): font})})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 20 100 Td (Python SQL) Tj ET")
        page[N("/Contents")] = writer._add_object(stream)
    if locked:
        writer.encrypt("sample")
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


class Imports(unittest.TestCase):
    def test_pdf(self):
        response = client.post("/extract", content=pdf(True))
        self.assertEqual(response.json(), {"text": "Python SQL"})
        self.assertEqual(response.headers["cache-control"], "no-store")

    def test_docx_table(self):
        out = BytesIO()
        with ZipFile(out, "w") as archive:
            archive.writestr("word/document.xml", f"""
            <document xmlns="{WORD[1:-1]}"><body><tbl><tr><tc><p>
            <r><t>Py</t></r><r><t>thon</t></r></p></tc></tr></tbl></body></document>""")
        cv = client.post("/extract", content=out.getvalue()).json()["text"]
        self.assertEqual(cv, "Python")
        plan = client.post("/prepare", json={"cv": cv, "job": "Python SQL"}).json()
        self.assertEqual(plan["plan"][0]["skill"], "SQL")

    def test_errors(self):
        for data, status in [(pdf(), 422), (pdf(locked=True), 422),
                             (b"PKbad", 422), (b"invalid", 415), (b"a"*(LIMIT+1), 413)]:
            self.assertEqual(client.post("/extract", content=data).status_code, status)
