from unittest import TestCase
from unittest.mock import patch
from tests.test_app import client


class Interview(TestCase):
    def turn(self, answer, **changes):
        data = dict(topic="Python", angle="Reliability", question="Why Python?", answer=answer)
        data.update(changes)
        return client.request("POST", "/interview/turn", json=data)

    @patch("httpx.Client.post", side_effect=AssertionError)
    def test_routes(self, _):
        self.assertEqual(self.turn(" ").status_code, 422)
        self.assertEqual(self.turn("I used Python").json()["action"], "clarify")
        answer = "I built a pipeline to process files in batches and tracked the output."
        self.assertIn("failure", self.turn(answer).json()["question"])
        self.assertIn("baseline", self.turn(answer, angle="Evaluation").json()["question"])
        history = [dict(question="Why?",answer=answer)]
        self.assertEqual(self.turn("I tested rollback.",history=history).json()["action"],"advance")

    def test_limit_and_repeat(self):
        item = dict(question="Why?",answer="Unsure")
        self.assertEqual(self.turn("Short",history=[item,item]).json()["action"],"advance")
        question = self.turn("Short").json()["question"]
        self.assertEqual(self.turn("Short",question=question).json()["action"],"advance")

    @patch("httpx.Client.post")
    def test_local(self, post):
        reply = post.return_value.raise_for_status.return_value.json
        reply.return_value = {"response":'{"action":"probe","question":"Which metric?","feedback":"Compare the results."}'}
        self.assertEqual(self.turn("Example",local_model=True).json()["question"],"Which metric?")
        self.assertTrue(post.call_args.args[0].startswith("http://127.0.0.1:11434/"))
        reply.return_value = {"response":"{}"}
        self.assertIn("offline", self.turn("Example",local_model=True).json()["mode"])
