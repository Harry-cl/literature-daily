from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class Article:
    """
    统一后的文献对象。

    为什么要先统一成一个数据结构？
    因为 PubMed、bioRxiv、arXiv 返回字段风格不同。
    只要先落到同一个 Article 结构，后面的过滤、去重、总结、渲染就都能复用。
    """
    source: str
    title: str
    abstract: str
    authors: List[str] = field(default_factory=list)
    affiliations: List[str] = field(default_factory=list)
    published_at: str = ""
    journal_or_server: str = ""
    doi: str = ""
    url: str = ""
    identifier: str = ""
    categories: List[str] = field(default_factory=list)
    matched_keywords: List[str] = field(default_factory=list)
    score: int = 0
    summary_purpose: str = ""
    summary_method: str = ""
    summary_conclusion: str = ""
    why_it_matters: str = ""
    raw: Optional[Dict] = None

    def unique_key(self) -> str:
        """
        用于去重的主键。
        优先使用 DOI，其次使用来源+identifier，最后退化成标题。
        """
        if self.doi:
            return f"doi::{self.doi.lower().strip()}"
        if self.identifier:
            return f"{self.source}::{self.identifier.lower().strip()}"
        return f"title::{self.normalized_title()}"

    def normalized_title(self) -> str:
        return " ".join(self.title.lower().strip().split())
