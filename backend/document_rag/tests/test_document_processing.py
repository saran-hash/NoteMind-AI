import unittest

from backend.document_rag.document_processing import chunk_text, normalize_text


class DocumentProcessingTests(unittest.TestCase):
    def test_normalize_text_preserves_paragraphs(self):
        self.assertEqual(
            normalize_text("  First   line  \n\n\n Second line "),
            "First line\n\nSecond line",
        )

    def test_chunk_text_returns_single_short_chunk(self):
        self.assertEqual(chunk_text("A short page."), ["A short page."])

    def test_chunk_text_splits_long_text_with_overlap(self):
        text = " ".join(f"word{i}" for i in range(120))
        chunks = chunk_text(text, max_chars=100, overlap_chars=20)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(chunks))
        self.assertTrue(all(len(chunk) <= 100 for chunk in chunks))
        self.assertTrue(any(
            set(left.split()) & set(right.split())
            for left, right in zip(chunks, chunks[1:])
        ))

    def test_invalid_chunk_sizes_are_rejected(self):
        with self.assertRaises(ValueError):
            chunk_text("text", max_chars=10, overlap_chars=10)


if __name__ == "__main__":
    unittest.main()
