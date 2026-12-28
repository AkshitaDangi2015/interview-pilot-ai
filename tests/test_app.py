import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


class Tests(unittest.TestCase):
    def test_private(self):
        with patch("backend.api.httpx.Client.post", side_effect=AssertionError):
            data = client.request("POST", "/prepare", json={
                "cv":"private@example.org Python","job":"Python SQL Docker",
                "profile":"Docker"}).json()
        self.assertNotIn("private@", str(data))
        self.assertEqual([x["skill"] for x in data["plan"]], ["Docker","SQL","Python"])
        self.assertTrue(data["plan"][0]["overlap"])
        self.assertFalse(data["plan"][0]["mentioned"])

    def test_no_match(self):
        self.assertEqual(client.post("/prepare", json={"cv":"a","job":"b"}).json()["plan"], [])

    def test_model(self):
        with patch("backend.api.httpx.Client.post") as post:
            post.return_value.raise_for_status.return_value.json.return_value = {"response":"Why SQL?"}
            result = client.request("POST","/prepare",json={"cv":"secret","job":"SQL","ollama":True})
            self.assertNotIn("secret", str(post.call_args))
            self.assertEqual(result.json()["questions"][0], "Why SQL?")

    def test_priority_and_evidence(self):
        plan = client.post("/prepare", json={
            "cv":"Projects:\nBuilt Python API\nNo SQL experience",
            "job":"Preferred: Docker\nRequired: SQL and Python"}).json()["plan"]
        self.assertEqual([x["skill"] for x in plan], ["SQL","Python","Docker"])
        self.assertFalse(plan[0]["mentioned"])
        self.assertEqual(plan[1]["evidence"], "project")
        self.assertEqual(plan[1]["cv_quote"], "Built Python API")

    def test_grounding(self):
        from backend.analysis_agents import analyze
        with patch("httpx.Client.post") as post:
            post.return_value.raise_for_status.return_value.json.return_value = {
                "response": '{"items":[{"skill":"Go","quote":"Built Go API","kind":"project"},'
                            '{"skill":"Rust","quote":"Used Rust","kind":"experience"}]}'}
            items, _ = analyze("Built Go API", False, [], True)
            self.assertEqual([i.skill for i in items], ["Go"])
            post.return_value.raise_for_status.return_value.json.return_value = {"response":"bad"}
            self.assertEqual(analyze("SQL required",True,["SQL"],True)[0][0].kind,"required")

    def test_consent(self):
        preview = client.post("/prepare",json={"cv":"Confidential Python","job":"SQL",
                                             "profile":"Sensitive SQL"}).json()["preview"]
        headers = {"x-confirm-cloud":"yes"}
        with patch("backend.api.coach") as coach:
            self.assertEqual(client.post("/coach",json=preview).status_code,400)
            self.assertEqual(client.post("/coach",json=[dict(preview[0],quote="secret")],
                                         headers=headers).status_code,400)
            coach.assert_not_called()
            coach.return_value = {"exercise":"Try a join","question":"Why?"}
            self.assertEqual(client.post("/coach",json=preview,headers=headers).status_code,200)
            coach.assert_called_once_with([{"skill":"SQL","requirement":"unspecified",
                                            "evidence":"no CV evidence"}])
