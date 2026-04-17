from __future__ import annotations

import datetime as dt
import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict

import yaml
from dotenv import load_dotenv


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def load_settings(project_root: Path) -> Dict[str, Any]:
    """
    统一加载 .env 和 yaml 配置。
    这样以后你想改查询式、输出标题、时区，不需要改 Python 代码。
    """
    load_dotenv(project_root / ".env")
    settings = {}
    for name in ["settings.yaml", "queries.yaml", "categories.yaml"]:
        with open(project_root / "config" / name, "r", encoding="utf-8") as f:
            settings[name] = yaml.safe_load(f)
    return settings


def today_str() -> str:
    return dt.date.today().isoformat()


def days_ago_str(days: int) -> str:
    return (dt.date.today() - dt.timedelta(days=days)).isoformat()


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def dump_json(path: Path, data: Any) -> None:
    ensure_dir(path.parent)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def get_env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def compact_spaces(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()
