from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from typing import List

import requests

from src.common.models import Article
from src.common.utils import compact_spaces

LOGGER = logging.getLogger(__name__)
BASE_URL = "http://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def _search_arxiv(query: str, max_results: int, timeout: int) -> List[Article]:
    params = {
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    response = requests.get(BASE_URL, params=params, timeout=timeout)
    response.raise_for_status()

    root = ET.fromstring(response.text)
    articles: List[Article] = []

    for entry in root.findall("atom:entry", ATOM_NS):
        title = compact_spaces(entry.findtext("atom:title", default="", namespaces=ATOM_NS))
        abstract = compact_spaces(entry.findtext("atom:summary", default="", namespaces=ATOM_NS))
        published_at = compact_spaces(entry.findtext("atom:published", default="", namespaces=ATOM_NS))
        entry_id = compact_spaces(entry.findtext("atom:id", default="", namespaces=ATOM_NS))
        authors = [
            compact_spaces(a.findtext("atom:name", default="", namespaces=ATOM_NS))
            for a in entry.findall("atom:author", ATOM_NS)
        ]
        categories = [c.attrib.get("term", "") for c in entry.findall("atom:category", ATOM_NS)]

        if not title:
            continue

        identifier = entry_id.rsplit("/", 1)[-1] if entry_id else ""
        articles.append(
            Article(
                source="arxiv",
                title=title,
                abstract=abstract,
                authors=[x for x in authors if x],
                affiliations=[],
                published_at=published_at[:10],
                journal_or_server="arXiv",
                doi="",
                url=entry_id,
                identifier=identifier,
                raw={"categories": categories},
            )
        )
    return articles


def collect_arxiv(queries: List[str], max_results: int, timeout: int) -> List[Article]:
    articles: List[Article] = []
    for query in queries:
        try:
            batch = _search_arxiv(query=query, max_results=max_results, timeout=timeout)
            LOGGER.info("arXiv query hit %s papers | %s", len(batch), query)
            articles.extend(batch)
        except Exception as exc:
            LOGGER.warning("arXiv query failed: %s | %s", query, exc)
    return articles
