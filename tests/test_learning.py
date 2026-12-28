import unittest
from unittest.mock import patch
from tests.test_app import client


class LearningTests(unittest.TestCase):
    def plan(self, minutes):
        return client.post("/prepare", json=dict(
            job="Required: SQL Docker Python", cv="Built Python scripts",
            profile="Docker monitoring", minutes=minutes))

    def test_budget_and_context(self):
        with patch("backend.learning.fetch_document", side_effect=AssertionError):
            for minutes in (10, 21, 60, 119, 240):
                plan = self.plan(minutes).json()["study"]
                blocks = plan["blocks"]
                self.assertEqual(sum(b["minutes"] for b in blocks), minutes)
                self.assertEqual(blocks[0]["topic"], "Docker")
                self.assertIn("Reliability", blocks[0]["reason"])
                self.assertEqual(len(plan["deferred"])+len(blocks), 3)
                for b in blocks:
                    self.assertGreater(b["minutes"], b["reading"]+b["rehearsal"])
        self.assertEqual(self.plan(9).status_code,422)

    def test_generic(self):
        data = client.post("/prepare",json=dict(job="Teaching",cv="Teacher",minutes=30)).json()
        self.assertEqual(data["study"]["blocks"][0]["reading"],0)

    @patch("backend.learning.fetch_document")
    def test_consent_and_scope(self, fetch):
        headers={"X-Check-Lessons":"1"}
        self.assertEqual(client.post("/lessons/Python").status_code,400)
        self.assertEqual(client.post("/lessons/unknown",headers=headers).status_code,400)
        fetch.assert_not_called()
        fetch.return_value = b'<a href="https://other.example/">Tutorial</a><a href="/lesson">Learn Python</a>' + b'x'*120
        result=client.post("/lessons/Python",headers=headers).json()
        self.assertEqual(fetch.call_count,2)
        self.assertEqual(result["lessons"][0]["url"],"https://docs.python.org/lesson")
        fetch.side_effect=TimeoutError
        self.assertFalse(client.post("/lessons/Python",headers=headers).json()["available"])

    def test_schedule_is_optional(self):
        for extra in ({}, {"minutes": None}):
            data = client.post("/prepare", json={"cv":"Python", "job":"SQL", **extra}).json()
            self.assertIsNone(data["study"])
            self.assertEqual(data["plan"][0]["skill"], "SQL")
            self.assertTrue(data["questions"])
