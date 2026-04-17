from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from typing import Dict, List

import requests

from src.common.models import Article
from src.common.utils import compact_spaces

LOGGER = logging.getLogger(__name__)
BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def _build_common_params(env: Dict[str, str]) -> Dict[str, str]:
    """
    NCBI 官方建议在请求中带上 tool / email；
    如果请求更频繁，则建议带 api_key。
    """
    params = {
        "tool": env.get("NCBI_TOOL", "gnn-literature-daily"),
        "email": env.get("NCBI_EMAIL", ""),
    }
    if env.get("NCBI_API_KEY"):
        params["api_key"] = env["NCBI_API_KEY"]
    return params


def search_pubmed(query: str, days: int, max_results: int, env: Dict[str, str], timeout: int) -> List[str]:
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": str(max_results),
        "sort": "pub date",
        "retmode": "json",
        "reldate": str(days),
        "datetype": "pdat",
    }
    params.update(_build_common_params(env))
    response = requests.get(f"{BASE_URL}/esearch.fcgi", params=params, timeout=timeout)
    response.raise_for_status()
    data = response.json()
    return data.get("esearchresult", {}).get("idlist", [])


def fetch_pubmed_details(pmids: List[str], env: Dict[str, str], timeout: int) -> List[Article]:
    if not pmids:
        return []

    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
    }
    params.update(_build_common_params(env))
    response = requests.get(f"{BASE_URL}/efetch.fcgi", params=params, timeout=timeout)
    response.raise_for_status()

    root = ET.fromstring(response.text)
    articles: List[Article] = []

    for node in root.findall(".//PubmedArticle"):
        title = compact_spaces("".join(node.findtext(".//ArticleTitle", default="")))
        abstract_parts = [
            compact_spaces("".join(elem.itertext()))
            for elem in node.findall(".//Abstract/AbstractText")
        ]
        abstract = " ".join([x for x in abstract_parts if x])

        author_names: List[str] = []
        affiliations: List[str] = []
        for author in node.findall(".//AuthorList/Author"):
            last_name = author.findtext("LastName", default="")
            fore_name = author.findtext("ForeName", default="")
            collective = author.findtext("CollectiveName", default="")
            name = collective or " ".join([fore_name, last_name]).strip()
            if name:
                author_names.append(name)
            for aff in author.findall(".//AffiliationInfo/Affiliation"):
                aff_text = compact_spaces("".join(aff.itertext()))
                if aff_text:
                    affiliations.append(aff_text)

        year = node.findtext(".//PubDate/Year", default="")
        month = node.findtext(".//PubDate/Month", default="")
        day = node.findtext(".//PubDate/Day", default="")
        date_str = "-".join([x for x in [year, month, day] if x])

        journal = compact_spaces(node.findtext(".//Journal/Title", default=""))
        pmid = compact_spaces(node.findtext(".//PMID", default=""))
        doi = ""
        for article_id in node.findall(".//ArticleId"):
            if article_id.attrib.get("IdType") == "doi":
                doi = compact_spaces("".join(article_id.itertext()))
                break

        if not title:
            continue

        articles.append(
            Article(
                source="pubmed",
                title=title,
                abstract=abstract,
                authors=author_names,
                affiliations=list(dict.fromkeys(affiliations)),
                published_at=date_str,
                journal_or_server=journal,
                doi=doi,
                url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
                identifier=pmid,
                raw={"pmid": pmid},
            )
        )
    return articles


def collect_pubmed(queries: List[str], days: int, max_results: int, env: Dict[str, str], timeout: int) -> List[Article]:
    """
    先 search 再 fetch，是 PubMed 最稳的常见访问方式。
    """
    pmid_pool: List[str] = []
    for query in queries:
        try:
            ids = search_pubmed(query=query, days=days, max_results=max_results, env=env, timeout=timeout)
            LOGGER.info("PubMed query hit %s papers | %s", len(ids), query)
            pmid_pool.extend(ids)
        except Exception as exc:
            LOGGER.warning("PubMed query failed: %s | %s", query, exc)

    pmid_pool = list(dict.fromkeys(pmid_pool))
    LOGGER.info("PubMed merged unique PMIDs: %s", len(pmid_pool))
    return fetch_pubmed_details(pmid_pool, env=env, timeout=timeout)
