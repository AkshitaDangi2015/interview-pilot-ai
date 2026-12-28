import unittest
from unittest.mock import patch

from fastapi import HTTPException
from tests.test_app import client
from backend.webjobs import extract, fetch, LIMIT


class WebJobs(unittest.TestCase):
    def test_graph(self):
        html = b'''<script type="application/ld+json">
        {"@graph":[{"@type":"JobPosting","title":"Analyst",
        "description":"<b>SQL</b>", "baseSalary":{"currency":"USD","value":75000}}]}
        </script>'''
        with patch("backend.webjobs.fetch", return_value=html):
            response = client.post("/job-url", json={"url":"https://example.org"},
                                   headers={"x-job-import":"1"})
        self.assertIn("USD 75000", response.json()["text"])
        self.assertIn("description: SQL", response.json()["text"])

    def test_plain(self):
        role = "Python developer " * 10
        self.assertEqual(extract(f"<nav>Home</nav><main>{role}<script>bad</script></main>"), role.strip())

    def test_blocked(self):
        with patch("backend.webjobs.httpx.Client") as outbound:
            for url in ["https://127.0.0.1", "https://169.254.169.254", "https://10.2.3.4",
                        "http://example.org", "https://user:pass@example.org", "https://example.org:8080"]:
                with self.assertRaises(HTTPException):
                    fetch(url)
            outbound.assert_not_called()

    @patch("backend.webjobs.socket.getaddrinfo", return_value=[(0,0,0,0,("93.184.216.34",443))])
    @patch("backend.webjobs.httpx.Client")
    def test_transport(self, http, dns):
        stream = http.return_value.__enter__.return_value.stream
        reply = stream.return_value.__enter__.return_value
        reply.is_redirect = True
        with self.assertRaises(HTTPException):
            fetch("https://example.org/job")
        self.assertEqual(stream.call_count, 1)
        self.assertEqual(str(stream.call_args.args[1]), "https://93.184.216.34/job")
        self.assertEqual(stream.call_args.kwargs["extensions"]["sni_hostname"], "example.org")
        reply.is_redirect = False
        reply.status_code = 200
        reply.headers = {"content-type":"text/html"}
        reply.iter_raw.return_value = [b"a" * (LIMIT+1)]
        with self.assertRaises(HTTPException):
            fetch("https://example.org/job")
