from __future__ import annotations

from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from .models import Paper


ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
ARXIV_API_URL = "https://export.arxiv.org/api/query"


class ArxivError(RuntimeError):
    pass


def fetch_recent_papers(
    query: str,
    *,
    category: str | None = None,
    days: int = 7,
    max_results: int = 10,
) -> list[Paper]:
    search_query = f'all:"{query}"'
    if category:
        search_query = f"cat:{category} AND {search_query}"

    params = {
        "search_query": search_query,
        "start": "0",
        "max_results": str(max_results),
        "sortBy": "lastUpdatedDate",
        "sortOrder": "descending",
    }
    url = f"{ARXIV_API_URL}?{urlencode(params)}"
    request = Request(url, headers={"User-Agent": "ai-paper-researcher/0.1"})

    try:
        with urlopen(request, timeout=30) as response:
            xml_bytes = response.read()
    except OSError as exc:
        raise ArxivError(f"Could not fetch arXiv results: {exc}") from exc

    papers = parse_arxiv_feed(xml_bytes)
    cutoff = datetime.now(UTC) - timedelta(days=days)
    return [paper for paper in papers if paper.updated >= cutoff]


def parse_arxiv_feed(xml_bytes: bytes) -> list[Paper]:
    root = ET.fromstring(xml_bytes)
    papers: list[Paper] = []

    for entry in root.findall("atom:entry", ATOM_NS):
        paper_id = _required_text(entry, "atom:id")
        title = _clean_text(_required_text(entry, "atom:title"))
        abstract = _clean_text(_required_text(entry, "atom:summary"))
        published = _parse_datetime(_required_text(entry, "atom:published"))
        updated = _parse_datetime(_required_text(entry, "atom:updated"))
        authors = tuple(
            _clean_text(author.findtext("atom:name", default="", namespaces=ATOM_NS))
            for author in entry.findall("atom:author", ATOM_NS)
        )
        categories = tuple(
            category.attrib["term"]
            for category in entry.findall("atom:category", ATOM_NS)
            if "term" in category.attrib
        )
        pdf_url = _find_pdf_url(entry)

        papers.append(
            Paper(
                paper_id=paper_id,
                title=title,
                authors=authors,
                abstract=abstract,
                url=paper_id,
                pdf_url=pdf_url,
                published=published,
                updated=updated,
                categories=categories,
            )
        )

    return papers


def _required_text(entry: ET.Element, path: str) -> str:
    value = entry.findtext(path, namespaces=ATOM_NS)
    if not value:
        raise ArxivError(f"arXiv feed entry is missing {path}")
    return value


def _clean_text(value: str) -> str:
    return " ".join(value.split())


def _parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _find_pdf_url(entry: ET.Element) -> str | None:
    for link in entry.findall("atom:link", ATOM_NS):
        if link.attrib.get("title") == "pdf" or link.attrib.get("type") == "application/pdf":
            return link.attrib.get("href")
    return None

