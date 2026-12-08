
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import main


class TestRAGAPI(unittest.TestCase):

    def setUp(self):
        # Mock document ingestion and retrieval
        self.ingest_patch = patch("main.rag.ingest")
        self.retrieve_patch = patch(
            "main.rag.retrieve",
            return_value=[
                {
                    "id": "leave_policy_0",
                    "text": "Employees are eligible for 12 casual leaves per year.",
                    "score": 0.9
                }
            ]
        )

        self.ingest_patch.start()
        self.retrieve_patch.start()

        self.client = TestClient(main.app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.ingest_patch.stop()
        self.retrieve_patch.stop()

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")

    def test_invalid_api_key(self):
        response = self.client.post(
            "/ask",
            json={"question": "How many casual leaves are available?"},
            headers={"X-API-Key": "invalid-test-key"}
        )

        self.assertEqual(response.status_code, 401)

    def test_ask_with_valid_api_key(self):
        response = self.client.post(
            "/ask",
            json={"question": "How many casual leaves are available?"},
            headers={"X-API-Key": main.API_KEY}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("12 casual leaves", response.json()["answer"])
        self.assertIn("leave_policy_0", response.json()["sources"])


if __name__ == "__main__":
    unittest.main()
