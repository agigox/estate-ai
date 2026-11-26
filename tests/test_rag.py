import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src import rag


FILE = "01-versailles-appartement.pdf"
OTHER = "02-sartrouville-maison.pdf"


class RAGTests(unittest.TestCase):
    def test_availability_forms_retrieve_original_evidence(self):
        filename = "04-saint-germain-appartement.pdf"
        chunk = {"filename": filename, "page": 2,
                 "text": "Sa disponibilité est prévue le 15 décembre 2026."}
        unrelated = {"filename": OTHER, "page": 2, "text": "disponible"}
        for word in ["disponible", "disponibles", "disponibilité", "disponibilités"]:
            with self.subTest(word=word):
                self.assertEqual(rag.retrieve_chunks(word, filename, [unrelated, chunk]), [chunk])
        self.assertEqual(rag.retrieve_chunks("année construction", filename, [chunk]), [])

    def test_source_reference_uses_selected_passage_metadata(self):
        passages = [{"filename": FILE, "page": 1}, {"filename": FILE, "page": 2}]
        self.assertEqual(rag.expand_source_references("Oui [Source 2].", passages),
                         f"Oui [{FILE}, page 2].")
        for text in [f"Oui ({FILE}, page 1).", "Je ne trouve pas cette information dans les extraits fournis."]:
            self.assertEqual(rag.expand_source_references(text, passages), text)
        for text in ["Source 0", "Source 3"]:
            with self.assertRaises(ValueError):
                rag.expand_source_references(text, passages)
        with self.assertRaises(ValueError):
            rag.expand_source_references("Oui (invented.pdf, page 1).", passages)

    def test_generated_source_reference_is_expanded_in_response(self):
        chunk = {"filename": FILE, "page": 1, "text": "2 chambres"}
        with patch("src.rag.Client") as client:
            client.return_value.chat.return_value = SimpleNamespace(
                message=SimpleNamespace(content="2 chambres [Source 1]."))
            result = rag.ask_documents("chambres", FILE, [chunk])
        self.assertEqual(result["answer"], f"2 chambres [{FILE}, page 1].")
        self.assertEqual(result["retrieved_passages"], [chunk])

    def test_chunk_overlap_and_page_metadata(self):
        words = [str(i) for i in range(95)]
        chunks = rag.create_chunks([
            {"filename": FILE, "page": 2, "text": " ".join(words)},
            {"filename": FILE, "page": 3, "text": ""},
        ])
        self.assertEqual([c["text"].split() for c in chunks],
                         [words[:50], words[40:90], words[80:]])
        self.assertTrue(all(c["page"] == 2 and c["filename"] == FILE for c in chunks))

    def test_ranking_is_confined_to_selected_document(self):
        chunks = [
            {"filename": OTHER, "page": 1, "text": "chambres prix demandé"},
            {"filename": FILE, "page": 1, "text": "prix"},
            {"filename": FILE, "page": 2, "text": "prix demandé"},
        ]
        result = rag.retrieve_chunks("Quel est le prix demandé à Versailles ?", FILE, chunks)
        self.assertEqual(result, [chunks[2], chunks[1]])

    def test_unknown_file_and_empty_evidence_never_call_model(self):
        with patch("src.rag.Client") as client:
            with self.assertRaises(ValueError):
                rag.ask_documents("prix", "../secret.pdf", [])
            result = rag.ask_documents("prix", FILE, [])
            self.assertEqual(result["retrieved_passages"], [])
            self.assertIn("Je ne trouve pas", result["answer"])
            client.assert_not_called()

    def test_each_call_uses_its_own_evidence_and_question(self):
        chunks = [{"filename": FILE, "page": 1, "text": "2 chambres"},
                  {"filename": OTHER, "page": 2, "text": "chauffage gaz"}]
        with patch("src.rag.Client") as client:
            client.return_value.chat.return_value = SimpleNamespace(
                message=SimpleNamespace(content="Answer"))
            first = rag.ask_documents("chambres", FILE, chunks)
            second = rag.ask_documents("chauffage", OTHER, chunks)
            self.assertEqual(first["retrieved_passages"], chunks[:1])
            self.assertEqual(second["retrieved_passages"], chunks[1:])
            prompt = client.return_value.chat.call_args.kwargs["messages"][1]["content"]
            self.assertIn("Page: 2", prompt)
            self.assertIn("chauffage gaz", prompt)
            self.assertNotIn(FILE, prompt)


if __name__ == "__main__":
    unittest.main()
