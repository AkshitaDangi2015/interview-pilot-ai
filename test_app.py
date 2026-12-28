import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


class Tests(unittest.TestCase):
    def test_private(self):
        with patch("app.httpx.Client.post", side_effect=AssertionError):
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
        with patch("app.httpx.Client.post") as post:
            post.return_value.raise_for_status.return_value.json.return_value = {"response":"Why SQL?"}
            result = client.request("POST","/prepare",json={"cv":"secret","job":"SQL","ollama":True})
            self.assertNotIn("secret", str(post.call_args))
            self.assertEqual(result.json()["questions"][0], "Why SQL?")
