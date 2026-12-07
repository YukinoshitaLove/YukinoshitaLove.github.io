"""Read public Google Scholar statistics and export a validated snapshot."""

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

from bs4 import BeautifulSoup


FALLBACK = Path(__file__).resolve().parents[1] / "_data" / "citations.json"
METRICS = {"Citations": "citedby", "h-index": "hindex", "i10-index": "i10index"}


def count(text):
    # Scholar marks some counts with a trailing asterisk.
    value = text.strip().removesuffix("*").strip().replace(",", "")
    if not value.isascii() or not value.isdigit():
        raise ValueError(f"Unrecognized Google Scholar count: {text!r}")
    return int(value)


def load_page(scholar_id, start):
    params = {"user": scholar_id, "hl": "en", "pagesize": 100}
    if start:
        params["cstart"] = start
    with urlopen("https://scholar.google.com/citations?" + urlencode(params), timeout=25) as response:
        html = response.read().decode(response.headers.get_content_charset() or "utf-8")
    return BeautifulSoup(html, "html.parser")


def read_profile(page, scholar_id):
    name = page.select_one("#gsc_prf_in")
    if not name or not name.get_text(strip=True):
        raise ValueError("Google Scholar did not return a public author profile")
    result = {"scholar_id": scholar_id, "name": name.get_text(strip=True)}
    for row in page.select("#gsc_rsb_st tbody tr"):
        cells = row.find_all("td", recursive=False)
        if len(cells) == 3 and cells[0].get_text(strip=True) in METRICS:
            key = METRICS[cells[0].get_text(strip=True)]
            result[key] = count(cells[1].get_text(strip=True))
            result[key + "5y"] = count(cells[2].get_text(strip=True))
    if not all(key in result for key in METRICS.values()):
        raise ValueError("Incomplete Google Scholar citation metrics")
    return result


def read_publications(page, scholar_id, start):
    publications = {}
    for row in page.select("#gsc_a_b tr.gsc_a_tr"):
        title = row.select_one("a.gsc_a_at[href]")
        citations = row.select_one("a.gsc_a_ac")
        if title is None or citations is None or not title.get_text(strip=True):
            raise ValueError("Incomplete Google Scholar publication row")
        query = parse_qs(urlsplit(title["href"]).query)
        paper_id = query.get("citation_for_view", [""])[0]
        if not paper_id.startswith(scholar_id + ":") or paper_id in publications:
            raise ValueError(f"Unexpected Google Scholar publication ID: {paper_id}")
        # Scholar uses an empty link with no destination for an uncited paper.
        text = citations.get_text(strip=True)
        citations_count = count(text) if text or citations.get("href") else 0
        publications[paper_id] = {
            "author_pub_id": paper_id,
            "bib": {"title": title.get_text(" ", strip=True)},
            "num_citations": citations_count,
        }
    label = page.select_one("#gsc_a_nn")
    # A valid-looking subset must not replace the last complete publication list.
    article_range = re.fullmatch(r"Articles? (\d+)(?:[–-](\d+))?", label.get_text(strip=True)) if label else None
    if not publications or not article_range:
        raise ValueError("Google Scholar returned an incomplete publication list")
    first, last = article_range.groups()
    if int(first) != start + 1 or int(last or first) != start + len(publications):
        raise ValueError("Google Scholar publication rows disagree with the displayed page range")
    return publications


def fetch_stats(scholar_id):
    page = load_page(scholar_id, 0)
    stats = read_profile(page, scholar_id)
    publications = {}
    while True:
        batch = read_publications(page, scholar_id, len(publications))
        if batch.keys() & publications.keys():
            raise ValueError("Google Scholar repeated a publication across result pages")
        publications.update(batch)
        more = page.select_one("#gsc_bpf_more")
        if more is None:
            raise ValueError("Missing Google Scholar publication pagination")
        if more.has_attr("disabled"):
            break
        page = load_page(scholar_id, len(publications))
    stats["publications"] = publications
    stats["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scholar-id", default=os.getenv("GOOGLE_SCHOLAR_ID"))
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    scholar_id = args.scholar_id or json.loads(FALLBACK.read_text(encoding="utf-8"))["scholar_id"]
    stats = fetch_stats(scholar_id)
    badge = {"schemaVersion": 1, "label": "citations", "message": str(stats["citedby"])}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, data in [("gs_data.json", stats), ("gs_data_shieldsio.json", badge)]:
        (args.output_dir / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{stats['name']}: {stats['citedby']} citations, {len(stats['publications'])} publications ({stats['updated']})")


if __name__ == "__main__":
    main()
