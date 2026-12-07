import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import openalex


def work(arxiv_id, work_id, count):
    url = f"https://openalex.org/{work_id}"
    return {"id": url, "ids": {"openalex": url, "arxiv": f"https://arxiv.org/abs/{arxiv_id}"}, "cited_by_count": count}


class OpenAlexRefreshTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.manifest = Path(temp.name) / "publications.yml"
        self.manifest.write_text("- key: first\n  arxiv_id: '2311.14900'\n- key: second\n  arxiv_id: '2607.25275'\n")
        self.output = Path(temp.name) / "openalex.json"
        self.output.write_bytes(b"previous snapshot")
        self.first = work("2311.14900", "W1", 73)

    def test_complete_snapshot(self):
        second = work("2607.25275", "W2", 0)
        with patch.object(openalex, "fetch_work", side_effect=[self.first, second]):
            openalex.refresh(self.manifest, self.output)
        data = json.loads(self.output.read_bytes())
        self.assertEqual(data["source"], "OpenAlex")
        self.assertEqual(data["total"], 73)
        self.assertEqual(data["publications"]["second"], {"arxiv_id": "2607.25275", "work_id": "W2", "cited_by_count": 0})

    def test_partial_and_mismatched_results_preserve_snapshot(self):
        for second in [work("2508.10779", "W2", 5), work("2607.25275", "W1", 1),
                       work("2607.25275", "W2", True), {"id": "https://openalex.org/W2"}]:
            with self.subTest(second=second), patch.object(openalex, "fetch_work", side_effect=[self.first, second]):
                with self.assertRaises(ValueError):
                    openalex.refresh(self.manifest, self.output)
                self.assertEqual(self.output.read_bytes(), b"previous snapshot")

    def test_http_errors_stop_without_publishing(self):
        for status in [403, 429]:
            error = HTTPError("url", status, "blocked", {}, None)
            with self.subTest(status=status), error, patch.object(openalex, "urlopen", side_effect=error) as request:
                with self.assertRaises(HTTPError):
                    openalex.refresh(self.manifest, self.output)
                request.assert_called_once()
                self.assertEqual(self.output.read_bytes(), b"previous snapshot")

    def test_arxiv_ids_must_remain_strings(self):
        self.manifest.write_text("- key: first\n  arxiv_id: 2311.14900\n")
        with self.assertRaises(ValueError):
            openalex.refresh(self.manifest, self.output)


if __name__ == "__main__":
    unittest.main()
