"""Check notebook retrieval/context wiring without downloading or calling models."""

import ast
import json
from pathlib import Path
import re
from types import SimpleNamespace
import unittest


class NotebookRagTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "notebooks/06-rag-document-assistant.ipynb"
        notebook = json.loads(path.read_text())
        self.scope = {
            "re": re,
            "property_names": {"a.pdf": "Appartement à Versailles", "b.pdf": "Maison à Poissy"},
            "chunks": [
                {"filename": "a.pdf", "page": 1, "text": "Le bien comprend 2 chambres."},
                {"filename": "b.pdf", "page": 2, "text": "Le bien comprend 3 chambres."},
            ],
            "instructions": "Use only the supplied passages.",
        }
        self.messages = []

        def chat(**kwargs):
            self.messages.append(kwargs["messages"])
            return SimpleNamespace(message=SimpleNamespace(content="test answer"))

        self.scope["client"] = SimpleNamespace(chat=chat)
        # Load only function definitions, never notebook model/evaluation calls.
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                for node in ast.parse("".join(cell["source"])).body:
                    if isinstance(node, ast.FunctionDef) and node.name in {"retrieve_chunks", "ask_documents"}:
                        exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), self.scope)

    def test_selected_file_and_fresh_context(self):
        ask = self.scope["ask_documents"]
        # There is deliberately no global index: the previous bug must fail here.
        ask("Combien de chambres ?", "a.pdf")
        ask("Combien de chambres ?", "b.pdf")
        first = self.messages[0][1]["content"]
        second = self.messages[1][1]["content"]
        self.assertIn("2 chambres", first)
        self.assertNotIn("b.pdf", first)
        self.assertIn("3 chambres", second)
        self.assertNotIn("a.pdf", second)

    def test_empty_retrieval_does_not_call_model(self):
        answer = self.scope["ask_documents"]("xyzabsent", "a.pdf")
        self.assertIn("Je ne trouve pas", answer)
        self.assertEqual(self.messages, [])

    def test_unknown_document_is_rejected(self):
        with self.assertRaises(ValueError):
            self.scope["retrieve_chunks"]("chambres", "unknown.pdf")


if __name__ == "__main__":
    unittest.main()
