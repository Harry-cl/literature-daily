from __future__ import annotations

import difflib
from typing import List

from src.common.models import Article


def deduplicate_articles(articles: List[Article], title_similarity_threshold: float = 0.97) -> List[Article]:
    """
    先按 DOI / identifier 去重，再做一次标题近似去重。
    这样能挡住：
    1. 多源重复；
    2. 同一源重复抓取；
    3. 标题仅有细微标点差别的重复记录。
    """
    exact_map = {}
    for article in articles:
        key = article.unique_key()
        if key not in exact_map:
            exact_map[key] = article
        else:
            if article.abstract and not exact_map[key].abstract:
                exact_map[key] = article

    exact_unique = list(exact_map.values())
    final_articles: List[Article] = []

    for article in exact_unique:
        duplicated = False
        for kept in final_articles:
            ratio = difflib.SequenceMatcher(
                None,
                article.normalized_title(),
                kept.normalized_title(),
            ).ratio()
            if ratio >= title_similarity_threshold:
                duplicated = True
                if article.score > kept.score:
                    final_articles.remove(kept)
                    final_articles.append(article)
                break
        if not duplicated:
            final_articles.append(article)

    return final_articles
