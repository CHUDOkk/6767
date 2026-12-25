import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from app import main

class APITest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.events = Path(self.temp.name) / "events.jsonl"
        p = patch.object(main, "EVENTS_PATH", self.events)
        p.start()
        self.addCleanup(p.stop)
        self.client = TestClient(main.app)
        self.addCleanup(self.client.close)

    def test_health(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["model_version"], "v1")
        self.assertEqual(result["model_sha256"], hashlib.sha256(main.MODEL_PATH.read_bytes()).hexdigest())

    def test_calculation(self):
        self.assertAlmostEqual(main.calculate_score(0.5, 0.5), 0.5)
        self.assertAlmostEqual(main.calculate_score(1, 0), 0.880797)
        self.assertAlmostEqual(main.calculate_score(0, 1), 0.119203)

    def test_prediction(self):
        response = self.client.post("/predict", json={"x1": 1, "x2": 0})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"score": 0.880797, "prediction": 1, "model_version": "v1"})
        event = json.loads(self.events.read_text())
        self.assertEqual(event["score"], 0.880797)
        self.assertIn("timestamp", event)

    def test_low_score(self):
        result = self.client.post("/predict", json={"x1": 0, "x2": 1})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["prediction"], 0)
        self.assertTrue(0 <= result.json()["score"] <= 1)

    def test_invalid_input(self):
        for payload in ({"x1": -1, "x2": 0}, {"x1": 0, "x2": 2}, {"x1": "bad", "x2": 0}, {"x1": 0}, {"x1": 0, "x2": 0, "extra": 1}):
            with self.subTest(payload=payload):
                self.assertEqual(self.client.post("/predict", json=payload).status_code, 422)
        self.assertFalse(self.events.exists())
