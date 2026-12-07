"""Read a Google Scholar author profile through the owner's SerpApi account."""

import argparse
import json
import os
import re
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from bs4 import BeautifulSoup

from main import read_publications, write_snapshot


ENGINE = "google_scholar_author"
API_URL = "https://serpapi.com/search.json"
PAGE_SIZE = 100


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(url):
    # API keys are query parameters. Never propagate a request URL or response body to CI.
    try:
        with build_opener(NoRedirect).open(url, timeout=30) as response:
            return response.read()
    except HTTPError as error:
        error.close()
        raise ValueError(f"SerpApi returned HTTP {error.code}") from None
    except (OSError, HTTPException):
        raise ValueError("SerpApi request failed") from None


def load_page(scholar_id, start, api_key):
    params = {"engine": ENGINE, "author_id": scholar_id, "hl": "en", "num": PAGE_SIZE, "api_key": api_key}
    if start:
        params["start"] = start
    page = json.loads(request(API_URL + "?" + urlencode(params)))
    query = page.get("search_parameters") or {}
    meta = page.get("search_metadata") or {}
    if page.get("error") or meta.get("status") != "Success":
        raise ValueError("SerpApi did not complete the Scholar search")
    if query.get("engine") != ENGINE or query.get("author_id") != scholar_id:
        raise ValueError("SerpApi returned a different search or author")
    return page


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Missing or invalid Scholar citation count")
    return value


def profile_metrics(page):
    metrics = {"citations": "citedby", "h_index": "hindex", "i10_index": "i10index"}
    result = {}
    for row in page["cited_by"]["table"]:
        for source, target in metrics.items():
            if source not in row:
                continue
            values = row[source]
            recent = [k for k in values if re.fullmatch(r"since_[0-9]{4}", k)]
            if target in result or len(recent) != 1:
                raise ValueError("Ambiguous Scholar profile metrics")
            result[target] = count(values.get("all"))
            result[target + "5y"] = count(values[recent[0]])
    if len(result) != 6:
        raise ValueError("Incomplete Scholar profile metrics")
    return result


def article_id(article, scholar_id):
    ids = set()
    if "citation_id" in article:
        ids.add(article["citation_id"])
    if "article_id" in article:
        ids.add(f"{scholar_id}:{article['article_id']}")
    if "link" in article:
        query = parse_qs(urlsplit(article["link"]).query)
        if query.get("user", [scholar_id]) != [scholar_id]:
            raise ValueError("Unexpected Scholar article author")
        ids.update(query.get("citation_for_view", []))
    if len(ids) != 1:
        raise ValueError("Missing or inconsistent Scholar article ID")
    paper_id = ids.pop()
    if not isinstance(paper_id, str) or not re.fullmatch(re.escape(scholar_id) + r":[A-Za-z0-9_-]+", paper_id):
        raise ValueError("Invalid Scholar article ID")
    return paper_id


def archived_counts(meta, scholar_id, start):
    # An absent JSON value also occurs for uncited articles. Check its actual Scholar row.
    search_id = meta.get("id", "")
    archive = meta.get("raw_html_file", "")
    if not re.fullmatch(r"[a-f0-9]+", search_id) or not re.fullmatch(
        r"https://serpapi\.com/searches/[A-Za-z0-9_-]+/" + search_id + r"\.html", archive
    ):
        raise ValueError("Missing SerpApi HTML archive for ambiguous Scholar counts")
    html = BeautifulSoup(request(archive), "html.parser", from_encoding="utf-8")
    return read_publications(html, scholar_id, start)


def read_batch(page, scholar_id, start):
    articles = page.get("articles")
    if not isinstance(articles, list) or not 0 < len(articles) <= PAGE_SIZE:
        raise ValueError("Empty or invalid Scholar article page")
    result = {}
    archived = None
    for article in articles:
        paper_id = article_id(article, scholar_id)
        title = article.get("title")
        if paper_id in result or not isinstance(title, str) or not title.strip():
            raise ValueError("Duplicate or incomplete Scholar article")
        cited_by = article.get("cited_by") or {}
        amount = cited_by.get("value")
        if amount is None:
            if archived is None:
                archived = archived_counts(page["search_metadata"], scholar_id, start)
            if paper_id not in archived:
                raise ValueError("Article missing from its Scholar HTML archive")
            amount = archived[paper_id]["num_citations"]
        result[paper_id] = {"author_pub_id": paper_id, "bib": {"title": title.strip()}, "num_citations": count(amount)}
    if archived is not None and result.keys() != archived.keys():
        raise ValueError("Scholar HTML archive and article list disagree")
    return result


def fetch_stats(scholar_id, api_key):
    if not api_key or not api_key.strip():
        raise ValueError("A SerpApi account and SERPAPI_KEY are required")
    start = 0
    publications = {}
    while True:
        page = load_page(scholar_id, start, api_key)
        observed = datetime.fromisoformat(page["search_metadata"]["processed_at"].replace(" UTC", "+00:00"))
        if observed.utcoffset() is None:
            raise ValueError("Missing timezone on SerpApi observation")
        if start == 0:
            name = page["author"]["name"]
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Missing Scholar author name")
            stats = {"scholar_id": scholar_id, "name": name.strip(), **profile_metrics(page)}
            observed_at = observed
        observed_at = min(observed_at, observed)
        batch = read_batch(page, scholar_id, start)
        if publications.keys() & batch.keys():
            raise ValueError("SerpApi repeated a Scholar article across pages")
        publications.update(batch)
        next_link = page.get("serpapi_pagination", {}).get("next")
        if next_link is None:
            break
        # Use only a validated offset. All outgoing API requests use our fixed endpoint.
        query = parse_qs(urlsplit(next_link).query)
        offsets = query.get("start", []) + query.get("cstart", [])
        start = len(publications)
        if query.get("author_id") != [scholar_id] or offsets != [str(start)]:
            raise ValueError("Unexpected SerpApi pagination offset or author")
    stats["publications"] = publications
    stats["updated"] = observed_at.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scholar-id", required=True)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    api_key = os.getenv("SERPAPI_KEY", "").strip()
    if not api_key:
        parser.exit(1, "This provider requires a SerpApi account and the SERPAPI_KEY secret.\n")
    try:
        stats = fetch_stats(args.scholar_id, api_key)
    except (KeyError, TypeError, AttributeError, ValueError) as error:
        # Malformed provider fields may contain arbitrary text. Do not print the response.
        if isinstance(error, ValueError) and str(error).startswith("SerpApi returned HTTP "):
            parser.exit(1, str(error) + "\n")
        parser.exit(1, "SerpApi could not provide a complete Google Scholar observation.\n")
    write_snapshot(stats, args.output_dir)


if __name__ == "__main__":
    main()
