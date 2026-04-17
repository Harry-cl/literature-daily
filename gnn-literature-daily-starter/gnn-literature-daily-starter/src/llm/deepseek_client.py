from __future__ import annotations

import json
from typing import List

import requests

from src.common.models import Article


SYSTEM_PROMPT = """
你是一个严谨的科研编辑助手。请阅读给定论文标题、摘要和分类标签，
输出严格 JSON，不要输出额外解释。
JSON 字段为：
{
  "purpose": "研究目的，1-2句中文",
  "method": "研究方法，1-3句中文",
  "conclusion": "研究结论，1-2句中文",
  "why_it_matters": "为什么值得关注，1句中文"
}
要求：
1. 不要编造摘要里没有的信息；
2. 不要空泛夸大；
3. 用能发给课题组成员阅读的中文；
4. 如果摘要信息不足，明确写“摘要未充分说明”。
""".strip()


def summarize_articles_with_deepseek(
    articles: List[Article],
    api_key: str,
    base_url: str,
    model: str,
    timeout: int,
) -> List[Article]:
    """
    DeepSeek 官方文档说明其 Chat API 采用与 OpenAI 兼容的格式。
    因此这里直接走 /chat/completions 即可。
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    for article in articles:
        user_prompt = f"""
标题：{article.title}
分类：{", ".join(article.categories) if article.categories else "未分类"}
摘要：{article.abstract or "无摘要"}
""".strip()

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }

        response = requests.post(
            f"{base_url.rstrip('/')}/chat/completions",
            headers=headers,
            json=payload,
            timeout=timeout,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        parsed = json.loads(content)

        article.summary_purpose = parsed.get("purpose", "")
        article.summary_method = parsed.get("method", "")
        article.summary_conclusion = parsed.get("conclusion", "")
        article.why_it_matters = parsed.get("why_it_matters", "")
    return articles
