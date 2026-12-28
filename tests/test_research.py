import unittest
from unittest.mock import patch
from tests.test_app import client


class Research(unittest.TestCase):
    def plan(self, **params):
        return client.post("/prepare", json=dict(cv="Built Python tools",job="Required Python and SQL", **params)).json()

    def test_perspective_before_questions(self):
        scientist = self.plan(profile="Research and evaluation of SQL")
        engineer = self.plan(profile="Monitoring SQL in production")
        self.assertNotEqual(scientist["questions"][0],engineer["questions"][0])
        self.assertIn("baseline",scientist["cards"][0]["follow"])
        self.assertIn("failure",engineer["cards"][0]["follow"])
        self.assertEqual(self.plan()["cards"][0]["angle"],"General")

    def test_company_panel_and_round(self):
        with patch("backend.webjobs.fetch", side_effect=AssertionError):
            data = self.plan(round_type="System design", sources=[
                dict(group="Interviewer",label="Lead",text="Python leadership"),
                dict(group="Company",label="Blog",url="https://example.org/post",text="SQL latency")])
        self.assertEqual(data["cards"][0]["angle"],"Scale")
        self.assertEqual(data["cards"][1]["angle"],"Impact")
        self.assertIn("Design",data["questions"][0])
        self.assertEqual(data["cards"][0]["refs"][0]["url"],"https://example.org/post")
        self.assertNotIn("latency",str(data["preview"]))

    def test_explicit_import(self):
        with patch("backend.webjobs.fetch",return_value=b"<main>Our engineering team maintains a distributed service.<script>hidden</script></main>") as fetch:
            body={"url":"https://example.org/blog"}
            self.assertEqual(client.post("/research",json=body).status_code,400)
            fetch.assert_not_called()
            result=client.post("/research",json=body,headers={"X-Research":"1"})
            self.assertNotIn("hidden",result.json()["text"])
            fetch.assert_called_once_with(body["url"])
