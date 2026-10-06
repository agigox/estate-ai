import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient

from api.main import create_app
from src.inference import load_bundle


class ScenarioModel:
    def predict(self, rows):
        # Deliberately descending values prove results are not sorted as a price range.
        assert rows.has_dependency.tolist() == [False, True]
        assert "valeur_fonciere" not in rows
        return np.array([200000., 180000.])


class APITests(unittest.TestCase):
    def setUp(self):
        self.metadata = {
            "model_version": "test", "data_version": "test",
            "support": {"78646|Appartement": {"n": 30, "area_min": 20, "area_max": 120,
                        "rooms_min": 1, "rooms_max": 6, "both_dependency_states": True}},
        }
        self.payload = dict(commune_code="78646", property_type="apartment",
                            built_area_m2=72., main_rooms=3, area_basis="dvf_built",
                            transaction_scope="single_dwelling_full_ownership")
        self.loader = patch("api.main.load_bundle", return_value=(ScenarioModel(), self.metadata))
        self.loader.start()
        self.client = TestClient(create_app())
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.loader.stop()

    def test_two_labeled_scenarios_not_sorted(self):
        response = self.client.post("/predict", json=self.payload)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["status"], "experimental")
        self.assertEqual([r["dependency_recorded"] for r in body["scenarios"]], [False, True])
        self.assertEqual([r["estimated_transaction_price_eur"] for r in body["scenarios"]], [200000, 180000])
        self.assertEqual(len(body["notices"]), 2)
        self.assertNotIn("confidence", body)

    def test_invalid_payloads(self):
        for change in [dict(built_area_m2=True), dict(built_area_m2="72"),
                       dict(built_area_m2=0), dict(main_rooms=2.5), dict(main_rooms=True),
                       dict(commune_code="75001"), dict(commune_code="78000\n"),
                       dict(property_type="office"), dict(valeur_fonciere=200000),
                       dict(area_basis="habitable"), dict(transaction_scope="partial_ownership")]:
            with self.subTest(change=change):
                self.assertEqual(self.client.post("/predict", json=self.payload | change).status_code, 422)

    def test_missing_fields(self):
        for field in self.payload:
            payload = self.payload.copy()
            del payload[field]
            self.assertEqual(self.client.post("/predict", json=payload).status_code, 422)

    def test_nonfinite_number_is_not_echoed(self):
        content = json.dumps(self.payload).replace("72.0", "NaN")
        response = self.client.post("/predict", content=content, headers={"Content-Type": "application/json"})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("NaN", response.text)

    def test_training_support_refusals(self):
        for change, code in [(dict(commune_code="78001"), "unsupported_commune_type"),
                             (dict(built_area_m2=121), "area_outside_training_support"),
                             (dict(main_rooms=7), "rooms_outside_training_support")]:
            response = self.client.post("/predict", json=self.payload | change)
            self.assertEqual(response.status_code, 422)
            self.assertEqual(response.json()["detail"]["code"], code)

    def test_unsupported_dependency_states(self):
        self.metadata["support"]["78646|Appartement"]["both_dependency_states"] = False
        response = self.client.post("/predict", json=self.payload)
        self.assertEqual(response.status_code, 422)

    def test_model_unavailable(self):
        with patch("api.main.load_bundle", side_effect=ValueError("private/path")):
            with TestClient(create_app()) as client:
                self.assertEqual(client.get("/health").status_code, 503)
                response = client.post("/predict", json=self.payload)
                self.assertEqual(response.status_code, 503)
                self.assertNotIn("private/path", response.text)

    def test_corrupt_artifact_rejected_before_deserialization(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            (directory / "metadata.json").write_text(json.dumps({"model_sha256": "wrong"}))
            (directory / "pipeline.joblib").write_bytes(b"not a model")
            with patch("src.inference.joblib.load") as loader:
                with self.assertRaises(ValueError):
                    load_bundle(directory)
                loader.assert_not_called()


if __name__ == "__main__":
    unittest.main()
