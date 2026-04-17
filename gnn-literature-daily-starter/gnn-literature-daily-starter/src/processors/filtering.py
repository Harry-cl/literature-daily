from __future__ import annotations

from typing import Dict, List, Tuple

from src.common.models import Article
from src.common.utils import compact_spaces


def _text(article: Article) -> str:
    return compact_spaces(" ".join([article.title, article.abstract])).lower()


def score_article(article: Article, category_cfg: Dict) -> Tuple[bool, Article]:
    """
    这是整个项目最关键的“主题理解层”。

    你的要求不是简单的“植物文献日报”，而是：
    1. 深度学习最重要；
    2. GNN / Graph Transformer 是最高优先级；
    3. 人类 / 动物中的方法学文献也要保留；
    4. 植物 / 农学 / 单细胞 / GWAS / TWAS / 调控网络依然要覆盖。

    所以这里采用“优先级打分 + 保留条件”双轨逻辑：
    - 命中 graph_ml / deep_learning_core / bioinformatics_method 这类 keep_if_matched 类别时，
      就算不是植物，也保留；
    - 命中其他偏生物学主题时，优先再看是否包含植物/农学限定词；
    - 最终得到一个分值，用于日报中的排序和重点推荐。
    """
    text = _text(article)
    categories = category_cfg["categories"]
    matched_labels: List[str] = []
    matched_keywords: List[str] = []
    score = 0
    keep = False

    for key, cfg in categories.items():
        hit_words = [kw for kw in cfg.get("keywords", []) if kw.lower() in text]
        if not hit_words:
            continue
        matched_labels.append(cfg["label"])
        matched_keywords.extend(hit_words)
        score += int(cfg.get("priority", 0))
        if cfg.get("keep_if_matched", False):
            keep = True

    plant_bonus_cfg = category_cfg.get("species_or_domain_keywords", {}).get("plant_focus", {})
    plant_hits = [kw for kw in plant_bonus_cfg.get("keywords", []) if kw.lower() in text]
    if plant_hits:
        score += int(plant_bonus_cfg.get("priority_bonus", 0))
        matched_keywords.extend(plant_hits)

    excludes = [kw for kw in category_cfg.get("exclude_keywords", []) if kw.lower() in text]
    if excludes:
        return False, article

    # 如果没命中任何核心类别，直接不保留。
    if not matched_labels:
        return False, article

    # 没命中“方法优先保留类”，但命中了植物/农学关键词，也保留。
    if not keep and plant_hits:
        keep = True

    article.categories = list(dict.fromkeys(matched_labels))
    article.matched_keywords = list(dict.fromkeys(matched_keywords))
    article.score = score
    return keep, article


def filter_articles(articles: List[Article], category_cfg: Dict) -> List[Article]:
    kept: List[Article] = []
    for article in articles:
        keep, scored = score_article(article, category_cfg)
        if keep:
            kept.append(scored)
    kept.sort(key=lambda x: x.score, reverse=True)
    return kept
