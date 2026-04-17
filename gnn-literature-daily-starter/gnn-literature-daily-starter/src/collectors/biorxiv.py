from __future__ import annotations

import logging
from typing import List

import requests

from src.common.models import Article
from src.common.utils import compact_spaces

LOGGER = logging.getLogger(__name__)
BASE_URL = "https://api.biorxiv.org/details/biorxiv"


def collect_biorxiv(days: int, timeout: int) -> List[Article]:
    """
    bioRxiv 官方 API 支持按“最近 N 天”抓取详情。
    这里先做全量抓近几天，再交给本地规则做主题筛选。
    这样比把复杂布尔表达式硬塞进 bioRxiv 更稳定。
    """
    url = f"{BASE_URL}/{days}d"
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    data = response.json()

    articles: List[Article] = []
    for item in data.get("collection", []):
        title = compact_spaces(item.get("title", ""))
        abstract = compact_spaces(item.get("abstract", ""))
        authors = [compact_spaces(x) for x in item.get("authors", "").split(";") if compact_spaces(x)]
        doi = compact_spaces(item.get("doi", ""))
        date_str = compact_spaces(item.get("date", ""))
        category = compact_spaces(item.get("category", ""))
        server = "bioRxiv"

        if not title:
            continue

        articles.append(
            Article(
                source="biorxiv",
                title=title,
                abstract=abstract,
                authors=authors,
                affiliations=[],
                published_at=date_str,
                journal_or_server=server,
                doi=doi,
                url=f"https://www.biorxiv.org/content/10.1101/{doi}v1" if doi else "",
                identifier=doi,
                raw={"category": category},
            )
        )
    LOGGER.info("bioRxiv collected %s records", len(articles))
    return articles
