import unittest
from contextlib import ExitStack
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import create_app


FILE = "01-versailles-appartement.pdf"
PASSAGE = {"filename": FILE, "page": 1, "text": "Il comprend 2 chambres."}


class DocumentAPITests(unittest.TestCase):
    def setUp(self):
        # RAG must work independently of the DVF model artifact.
        loader = patch("api.main.load_bundle", side_effect=ValueError("No artifact"))
        loader.start()
        self.addCleanup(loader.stop)
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.client = stack.enter_context(TestClient(create_app()))
        self.pages = stack.enter_context(patch("api.main.load_documents", return_value=[PASSAGE]))
        self.answer = stack.enter_context(patch("api.main.ask_documents", return_value={
            "answer": "2 chambres (01-versailles-appartement.pdf, page 1).",
            "retrieved_passages": [PASSAGE],
        }))
        self.payload = {"question": "Combien de chambres ?", "filename": FILE}

    def test_answer_and_evidence_without_dvf_artifact(self):
        response = self.client.post("/documents/ask", json=self.payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), self.answer.return_value)
        self.answer.assert_called_once_with(self.payload["question"], FILE, [PASSAGE])

    def test_missing_information_is_a_successful_answer(self):
        self.answer.return_value = {
            "answer": "Je ne trouve pas cette information dans les extraits fournis.",
            "retrieved_passages": [],
        }
        self.assertEqual(self.client.post("/documents/ask", json=self.payload).json(),
                         self.answer.return_value)

    def test_invalid_input_is_rejected_before_loading(self):
        for change in [{"question": "   "}, {"question": ""}, {"question": 42},
                       {"question": "x" * 1001}, {"filename": None}, {"extra": True}]:
            with self.subTest(change=change):
                response = self.client.post("/documents/ask", json=self.payload | change)
                self.assertEqual(response.status_code, 422)
                self.assertEqual(response.json(), {"detail": {"code": "invalid_input"}})
        self.pages.assert_not_called()
        self.answer.assert_not_called()

    def test_unknown_filename_is_not_read(self):
        response = self.client.post("/documents/ask", json=self.payload | {"filename": "../secret.pdf"})
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["detail"]["code"], "unknown_document")
        self.pages.assert_not_called()

    def test_selected_document_missing_or_empty(self):
        for pages in [[], [PASSAGE | {"text": " "}]]:
            self.pages.return_value = pages
            response = self.client.post("/documents/ask", json=self.payload)
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json()["detail"]["code"], "document_unavailable")
        self.answer.assert_not_called()

    def test_pdf_and_model_failures_do_not_leak_details(self):
        for dependency in [self.pages, self.answer]:
            with self.subTest(dependency=dependency):
                dependency.side_effect = RuntimeError("private/path and backend details")
                response = self.client.post("/documents/ask", json=self.payload)
                self.assertEqual(response.status_code, 503)
                self.assertEqual(response.json(), {"detail": {"code": "document_assistant_unavailable"}})
                dependency.side_effect = None

    def test_malformed_generated_result_returns_controlled_error(self):
        self.answer.return_value = {"answer": None, "retrieved_passages": [PASSAGE]}
        response = self.client.post("/documents/ask", json=self.payload)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"]["code"], "document_assistant_unavailable")
