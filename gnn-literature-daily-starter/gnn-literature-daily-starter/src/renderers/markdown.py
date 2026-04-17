from __future__ import annotations

from typing import List

from src.common.models import Article


def _article_block(article: Article, index: int) -> str:
    authors = "、".join(article.authors[:8]) if article.authors else "未提供"
    categories = "｜".join(article.categories) if article.categories else "未分类"
    keywords = ", ".join(article.matched_keywords[:10]) if article.matched_keywords else "无"
    return f"""
### {index}. {article.title}

- **来源**：{article.source} | **日期**：{article.published_at or "未知"} | **载体**：{article.journal_or_server or "未知"}
- **作者**：{authors}
- **分类**：{categories}
- **优先级得分**：{article.score}
- **命中关键词**：{keywords}
- **链接**：{article.url or "无"}

**研究目的**：{article.summary_purpose or "未生成"}

**研究方法**：{article.summary_method or "未生成"}

**研究结论**：{article.summary_conclusion or "未生成"}

**为什么值得关注**：{article.why_it_matters or "未生成"}
""".strip()


def render_markdown_report(
    title: str,
    report_date: str,
    articles: List[Article],
    top_n: int = 8,
) -> str:
    top_articles = articles[:top_n]
    all_blocks = "\n\n".join(_article_block(article, i + 1) for i, article in enumerate(articles))
    top_titles = "\n".join(f"{i+1}. {a.title}" for i, a in enumerate(top_articles))

    return f"""
# {title}（{report_date}）

## 今日概览

- 今日入选文献数：**{len(articles)}**
- 最高优先级主题：**图学习 / GNN / Graph Transformer > 深度学习核心方法 > 单细胞 / GWAS / TWAS / 调控网络**
- 适用范围：**植物 / 农学 + 人类 / 动物 / 泛生物方法学**
- 排序原则：**GNN/Graph Transformer 优先，其次深度学习核心方法，再到生信方法与重点应用场景**

## 今日重点推荐

{top_titles if top_titles else "今日暂无命中文献。"}

## 完整文献列表

{all_blocks if all_blocks else "今日暂无命中文献。"}
""".strip() + "\n"
