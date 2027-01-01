import tempfile
import unittest
from pathlib import Path
from localmind import chunks, search, tokens


class SearchTests(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(tokens("Orbit, EARTH!"), ["orbit", "earth"])

    def test_ranking_and_empty(self):
        records = [("a", 1, "earth orbit satellite"), ("b", 1, "garden flowers")]
        self.assertEqual(search(records, "satellite")[0][1][0], "a")
        self.assertEqual(search(records, "unknown"), [])
        self.assertEqual(search([], "earth"), [])

    def test_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "notes.md").write_text("one two three four", encoding="utf-8")
            Path(tmp, "ignore.bin").write_bytes(b"ignored")
            self.assertEqual(len(chunks(tmp, 2)), 2)


if __name__ == "__main__":
    unittest.main()
