
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import main


class TestRAGEvaluation(unittest.TestCase):

    def setUp(self):
        self.ingest_patch = patch("main.rag.ingest")

        def mock_retrieve(question, top_k=3):
            question = question.lower()

            if "casual" in question:
                return [{
                    "id": "leave_policy_0",
                    "text": "Employees are eligible for 12 casual leaves per year.",
                    "score": 0.9
                }]

            if "sick" in question:
                return [{
                    "id": "leave_policy_1",
                    "text": "Employees receive 12 sick leaves per year.",
                    "score": 0.9
                }]

            return []

        self.retrieve_patch = patch(
            "main.rag.retrieve",
            side_effect=mock_retrieve
        )

        self.ingest_patch.start()
        self.retrieve_patch.start()

        self.client = TestClient(main.app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.ingest_patch.stop()
        self.retrieve_patch.stop()

    def test_casual_leave_evaluation(self):
        response = self.client.post(
            "/ask",
            json={"question": "How many casual leaves are available?"},
            headers={"X-API-Key": main.API_KEY}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("12 casual leaves", response.json()["answer"])

    def test_sick_leave_evaluation(self):
        response = self.client.post(
            "/ask",
            json={"question": "How many sick leaves are available?"},
            headers={"X-API-Key": main.API_KEY}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("12 sick leaves", response.json()["answer"])


if __name__ == "__main__":
    unittest.main()
