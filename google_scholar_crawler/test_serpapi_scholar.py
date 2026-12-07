import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import serpapi_scholar as api


AUTHOR = "exampleAAAAJ"
ARCHIVE = "https://serpapi.com/searches/b001/abc123.html"


def page(article, amount):
    return {
        "search_parameters": {"engine": api.ENGINE, "author_id": AUTHOR},
        "search_metadata": {"status": "Success", "processed_at": "2026-08-04 06:07:08 UTC",
                            "id": "abc123", "raw_html_file": ARCHIVE},
        "author": {"name": "Example Author"},
        "articles": [{"citation_id": f"{AUTHOR}:{article}", "title": article, "cited_by": {"value": amount}}],
        "cited_by": {"table": [{k: {"all": v, "since_2021": v}} for k, v in
                               [("citations", 52), ("h_index", 3), ("i10_index", 2)]]},
    }


class SerpApiTest(unittest.TestCase):
    def test_cli_two_pages_use_author_total_and_source_timestamp(self):
        first = page("paper1", 7)
        first["serpapi_pagination"] = {"next": f"{api.API_URL}?cstart=1&author_id={AUTHOR}"}
        second = page("paper2", 0)
        second["articles"][0].pop("citation_id")
        second["articles"][0]["article_id"] = "paper2"
        with tempfile.TemporaryDirectory() as output:
            argv = ["crawler", "--scholar-id", AUTHOR, "--output-dir", output]
            with patch.object(sys, "argv", argv), patch.dict("os.environ", SERPAPI_KEY="test-key"), \
                    patch.object(api, "request", side_effect=[json.dumps(first), json.dumps(second)]) as reads:
                api.main()
            stats = json.loads((Path(output) / "gs_data.json").read_text(encoding="utf-8"))
            badge = json.loads((Path(output) / "gs_data_shieldsio.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["updated"], "2026-08-04T06:07:08Z")
            self.assertEqual(stats["citedby"], 52)
            self.assertEqual(badge["message"], "52")
            self.assertEqual(stats["publications"][f"{AUTHOR}:paper2"]["num_citations"], 0)
            self.assertIn("start=1", reads.call_args.args[0])

    def test_missing_value_requires_matching_uncited_row(self):
        data = page("paper1", None)
        html = f"""<span id="gsc_a_nn">Articles 1–1</span><table id="gsc_a_b"><tr class="gsc_a_tr">
              <td><a class="gsc_a_at" href="?citation_for_view={AUTHOR}:paper1">paper1</a></td>
              <td><a class="gsc_a_ac"></a></td></tr></table>""".encode()
        with patch.object(api, "request", side_effect=[json.dumps(data), html]) as reads:
            result = api.fetch_stats(AUTHOR, "test-key")
            self.assertEqual(result["publications"][f"{AUTHOR}:paper1"]["num_citations"], 0)
            self.assertEqual(reads.call_args.args[0], ARCHIVE)
        data["search_metadata"]["raw_html_file"] = "https://example.org/searches/b001/abc123.html"
        with patch.object(api, "request", return_value=json.dumps(data)) as reads, self.assertRaises(ValueError):
            api.fetch_stats(AUTHOR, "test-key")
        self.assertEqual(reads.call_count, 1)

    def test_wrong_author_inconsistent_article_and_skipped_page(self):
        for change in (
            lambda p: p["search_parameters"].update(author_id="foreign"),
            lambda p: p["articles"][0].update(citation_id="foreign:paper"),
            lambda p: p["articles"][0].update(article_id="conflicting-id"),
            lambda p: p.update(serpapi_pagination={"next": f"{api.API_URL}?start=3&author_id={AUTHOR}"}),
            lambda p: p["cited_by"]["table"][0]["citations"].update(all=None),
        ):
            data = page("paper1", 1)
            change(data)
            with patch.object(api, "request", return_value=json.dumps(data)), self.assertRaises(ValueError):
                api.fetch_stats(AUTHOR, "test-key")

    def test_key_absence_and_redacted_errors(self):
        with patch.object(api, "request") as reads, self.assertRaises(ValueError):
            api.fetch_stats(AUTHOR, "")
        reads.assert_not_called()
        with patch.object(api, "build_opener") as opener:
            opener.return_value.open.side_effect = HTTPError("https://example.org/?api_key=test-key", 401,
                                                             "failed with test-key", None, None)
            with self.assertRaisesRegex(ValueError, "^SerpApi returned HTTP 401$"):
                api.fetch_stats(AUTHOR, "test-key")


if __name__ == "__main__":
    unittest.main()
