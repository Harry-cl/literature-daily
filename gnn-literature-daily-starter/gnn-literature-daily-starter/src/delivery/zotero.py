from __future__ import annotations

from typing import List

import requests

from src.common.models import Article


def build_zotero_items(articles: List[Article]) -> List[dict]:
    """
    把统一后的 Article 转为 Zotero 可写入的 journalArticle / preprint 风格对象。
    这里只给出最常用字段，后续你可以再补 tags、collections、extra。
    """
    items = []
    for article in articles:
        item_type = "journalArticle" if article.source == "pubmed" else "preprint"
        creators = []
        for name in article.authors[:20]:
            if " " in name:
                first, last = name.rsplit(" ", 1)
                creators.append(
                    {
                        "creatorType": "author",
                        "firstName": first,
                        "lastName": last,
                    }
                )
            else:
                creators.append(
                    {
                        "creatorType": "author",
                        "name": name,
                    }
                )

        items.append(
            {
                "itemType": item_type,
                "title": article.title,
                "abstractNote": article.abstract,
                "creators": creators,
                "date": article.published_at,
                "publicationTitle": article.journal_or_server,
                "DOI": article.doi,
                "url": article.url,
                "tags": [{"tag": tag} for tag in article.categories],
                "extra": f"Source: {article.source}\nScore: {article.score}",
            }
        )
    return items


def push_to_zotero(
    articles: List[Article],
    library_type: str,
    library_id: str,
    api_key: str,
    timeout: int,
) -> requests.Response:
    """
    Zotero 写入需要具备写权限的 API key。
    """
    endpoint = f"https://api.zotero.org/{library_type}s/{library_id}/items"
    headers = {
        "Zotero-API-Key": api_key,
        "Content-Type": "application/json",
    }
    payload = build_zotero_items(articles)
    response = requests.post(endpoint, headers=headers, json=payload, timeout=timeout)
    response.raise_for_status()
    return response
