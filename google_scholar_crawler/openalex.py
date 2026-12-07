"""Fetch OpenAlex citation counts for the site's selected publications."""

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote
from urllib.request import Request, urlopen

import yaml


DATA = Path(__file__).resolve().parents[1] / "_data"
ARXIV_ID = re.compile(r"(?:\d{4}\.\d{4,5}|[A-Za-z][A-Za-z0-9.-]*/\d{7})")
WORK_URL = re.compile(r"https://openalex\.org/(W[1-9]\d*)")


def selected_papers(manifest):
    entries = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        raise ValueError("The publications manifest must contain at least one paper")
    papers = {}
    for entry in entries:
        key = entry.get("key")
        arxiv_id = entry.get("arxiv_id")
        if not isinstance(key, str) or not key or key in papers:
            raise ValueError(f"Missing or duplicate publication key: {key!r}")
        if not isinstance(arxiv_id, str) or not ARXIV_ID.fullmatch(arxiv_id) or arxiv_id in papers.values():
            raise ValueError(f"{key}: expected a unique arXiv identifier as a quoted string")
        papers[key] = arxiv_id
    return papers


def fetch_work(arxiv_id, api_key):
    url = f"https://api.openalex.org/works/arxiv:{quote(arxiv_id, safe='/')}?select=id,ids,cited_by_count"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        return json.load(response)


def snapshot(papers, api_key):
    publications = {}
    work_ids = set()
    for key, arxiv_id in papers.items():
        work = fetch_work(arxiv_id, api_key)
        ids = work.get("ids") or {}
        if ids.get("arxiv") not in (f"https://arxiv.org/abs/{arxiv_id}", f"http://arxiv.org/abs/{arxiv_id}"):
            raise ValueError(f"{key}: OpenAlex returned a different or missing arXiv ID")
        url = work.get("id")
        match = WORK_URL.fullmatch(url) if isinstance(url, str) else None
        if not match or ids.get("openalex") != url or match[1] in work_ids:
            raise ValueError(f"{key}: missing, inconsistent or duplicate OpenAlex work ID")
        count = work.get("cited_by_count")
        if type(count) is not int or count < 0:
            raise ValueError(f"{key}: invalid OpenAlex citation count")
        work_ids.add(match[1])
        publications[key] = {"arxiv_id": arxiv_id, "work_id": match[1], "cited_by_count": count}
    return {
        "source": "OpenAlex",
        "updated": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "publications": publications,
        "total": sum(p["cited_by_count"] for p in publications.values()),
    }


def refresh(manifest, output, api_key=None):
    data = snapshot(selected_papers(manifest), api_key)
    temp = NamedTemporaryFile("w", encoding="utf-8", dir=output.parent, delete=False)
    temp_path = Path(temp.name)
    try:
        with temp:
            json.dump(data, temp, indent=2)
            temp.write("\n")
        temp_path.replace(output)
    finally:
        temp_path.unlink(missing_ok=True)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DATA / "openalex.json")
    args = parser.parse_args()
    data = refresh(DATA / "publications.yml", args.output, os.getenv("OPENALEX_API_KEY"))
    print(f"OpenAlex: {data['total']} citations across {len(data['publications'])} selected papers ({data['updated']})")
