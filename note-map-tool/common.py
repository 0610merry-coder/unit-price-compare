from __future__ import annotations

import hashlib
import html
import re
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Iterable

try:
    import pandas as pd
except ImportError as exc:  # pragma: no cover - depends on local environment
    raise SystemExit(
        "pandas が見つかりません。先に `pip install -r requirements.txt` を実行してください。"
    ) from exc

try:
    import yaml
except ImportError as exc:  # pragma: no cover - depends on local environment
    raise SystemExit(
        "pyyaml が見つかりません。先に `pip install -r requirements.txt` を実行してください。"
    ) from exc

try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:  # pragma: no cover - Python 3.11 includes zoneinfo
    ZoneInfo = None
    ZoneInfoNotFoundError = Exception


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
THEME_MAPS_DIR = OUTPUT_DIR / "theme_maps"
CONFIG_PATH = BASE_DIR / "config.yml"
ARTICLES_CSV = DATA_DIR / "articles.csv"
EDGES_CSV = DATA_DIR / "edges.csv"

DEFAULT_CONFIG = {
    "note_rss_url": "https://note.com/yasuyasu_02/rss",
    "timezone": "Asia/Tokyo",
}

ARTICLES_COLUMNS = [
    "id",
    "title",
    "url",
    "published_at",
    "summary",
    "category",
    "role",
    "paid_or_free",
    "cta_exists",
    "cta_to",
    "next_article_1",
    "next_article_2",
    "priority",
    "memo",
    "status",
    "hub_article",
]

EDGES_COLUMNS = ["source_id", "target_id", "relation_type", "strength", "memo"]

CATEGORY_KEYWORDS = {
    "セックスレス": ["セックスレス", "レス", "夫婦生活"],
    "夫婦関係": ["妻", "夫", "夫婦", "会話", "関係"],
    "AI相談": ["AI", "ChatGPT", "プロンプト"],
    "風俗・不倫・離婚": ["風俗", "不倫", "離婚", "コスト"],
    "診断": ["診断", "タイプ", "タイプ別"],
    "妊活・身体": ["妊活", "ED", "性欲", "身体", "巨乳"],
    "行動テンプレ": ["テンプレ", "チェックリスト", "方法", "一歩"],
}

ROLE_KEYWORDS = {
    "入口記事": ["巨乳", "風俗", "不倫", "離婚", "最短", "なぜ", "本当"],
    "共感記事": ["つらい", "拒否", "苦しい", "わからない", "孤独"],
    "教育記事": ["原因", "構造", "日常", "話し合い", "誤解"],
    "行動記事": ["方法", "テンプレ", "プロンプト", "チェックリスト", "一歩"],
    "有料導線記事": ["診断", "タイプ", "完全版", "対策"],
    "商品記事": ["有料", "マニュアル", "ロードマップ"],
}

ROLE_ORDER = [
    "入口記事",
    "共感記事",
    "教育記事",
    "行動記事",
    "有料導線記事",
    "商品記事",
    "未分類",
]

ROLE_CLASS_MAP = {
    "入口記事": "entry",
    "共感記事": "empathy",
    "教育記事": "education",
    "行動記事": "action",
    "有料導線記事": "lead",
    "商品記事": "product",
    "未分類": "unknown",
}

CTA_KEYWORDS = [
    "診断",
    "有料",
    "note",
    "完全版",
    "タイプ別",
    "購入",
    "詳しくはこちら",
    "続きはこちら",
]


def ensure_directories() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    THEME_MAPS_DIR.mkdir(parents=True, exist_ok=True)


def normalize_columns(df: pd.DataFrame, required_columns: list[str]) -> pd.DataFrame:
    for column in required_columns:
        if column not in df.columns:
            df[column] = ""
    extra_columns = [column for column in df.columns if column not in required_columns]
    return df[required_columns + extra_columns].fillna("").astype(str)


def ensure_csvs() -> None:
    ensure_directories()
    if not ARTICLES_CSV.exists():
        write_articles(pd.DataFrame(columns=ARTICLES_COLUMNS))
    else:
        articles = pd.read_csv(ARTICLES_CSV, dtype=str, encoding="utf-8-sig").fillna("")
        normalized = normalize_columns(articles, ARTICLES_COLUMNS)
        if list(articles.columns) != list(normalized.columns):
            write_articles(normalized)

    if not EDGES_CSV.exists():
        write_edges(pd.DataFrame(columns=EDGES_COLUMNS))
    else:
        edges = pd.read_csv(EDGES_CSV, dtype=str, encoding="utf-8-sig").fillna("")
        normalized = normalize_columns(edges, EDGES_COLUMNS)
        if list(edges.columns) != list(normalized.columns):
            write_edges(normalized)


def read_articles() -> pd.DataFrame:
    ensure_csvs()
    articles = pd.read_csv(ARTICLES_CSV, dtype=str, encoding="utf-8-sig").fillna("")
    return normalize_columns(articles, ARTICLES_COLUMNS)


def write_articles(df: pd.DataFrame) -> None:
    ensure_directories()
    normalize_columns(df, ARTICLES_COLUMNS).to_csv(ARTICLES_CSV, index=False, encoding="utf-8")


def read_edges() -> pd.DataFrame:
    ensure_csvs()
    edges = pd.read_csv(EDGES_CSV, dtype=str, encoding="utf-8-sig").fillna("")
    return normalize_columns(edges, EDGES_COLUMNS)


def write_edges(df: pd.DataFrame) -> None:
    ensure_directories()
    normalize_columns(df, EDGES_COLUMNS).to_csv(EDGES_CSV, index=False, encoding="utf-8")


def load_config() -> dict[str, str]:
    if not CONFIG_PATH.exists():
        return DEFAULT_CONFIG.copy()

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        loaded = yaml.safe_load(file) or {}

    config = DEFAULT_CONFIG.copy()
    config.update({key: value for key, value in loaded.items() if value is not None})
    return config


def get_timezone(timezone_name: str):
    if ZoneInfo is not None:
        try:
            return ZoneInfo(timezone_name)
        except ZoneInfoNotFoundError:
            pass

    if timezone_name == "Asia/Tokyo":
        return timezone(timedelta(hours=9), name="Asia/Tokyo")

    return timezone.utc


def parse_datetime(value: object, timezone_name: str = "Asia/Tokyo") -> datetime | None:
    if value is None or value == "":
        return None

    tz = get_timezone(timezone_name)
    parsed: datetime | None = None

    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, (tuple, list)) and len(value) >= 6:
        parsed = datetime(*value[:6], tzinfo=timezone.utc)
    else:
        text = str(value).strip()
        if not text:
            return None

        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            try:
                parsed = parsedate_to_datetime(text)
            except (TypeError, ValueError, IndexError, OverflowError):
                for date_format in ("%Y-%m-%d", "%Y/%m/%d", "%Y年%m月%d日"):
                    try:
                        parsed = datetime.strptime(text, date_format)
                        break
                    except ValueError:
                        continue

    if parsed is None:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=tz)
    return parsed.astimezone(tz)


def format_datetime(value: object, timezone_name: str = "Asia/Tokyo") -> str:
    parsed = parse_datetime(value, timezone_name)
    if parsed is None:
        return ""
    return parsed.isoformat(timespec="seconds")


def clean_html_text(value: object) -> str:
    text = html.unescape(str(value or ""))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def make_article_id(url: str) -> str:
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:10].upper()
    return f"A{digest}"


def make_unique_article_id(url: str, existing_ids: Iterable[str]) -> str:
    existing = set(existing_ids)
    base_id = make_article_id(url)
    if base_id not in existing:
        return base_id

    index = 2
    while f"{base_id}_{index}" in existing:
        index += 1
    return f"{base_id}_{index}"


def classify_by_keywords(title: str, summary: str, keyword_map: dict[str, list[str]]) -> str:
    haystack = f"{title} {summary}".lower()
    for label, keywords in keyword_map.items():
        if any(keyword.lower() in haystack for keyword in keywords):
            return label
    return "未分類"


def detect_category(title: str, summary: str) -> str:
    return classify_by_keywords(title, summary, CATEGORY_KEYWORDS)


def detect_role(title: str, summary: str) -> str:
    return classify_by_keywords(title, summary, ROLE_KEYWORDS)


def detect_cta_exists(title: str, summary: str) -> str:
    haystack = f"{title} {summary}".lower()
    return "あり" if any(keyword.lower() in haystack for keyword in CTA_KEYWORDS) else "要確認"


def detect_priority(role: str, cta_exists: str) -> str:
    if cta_exists == "あり":
        return "低"
    if role == "入口記事":
        return "高"
    if role in {"共感記事", "教育記事"}:
        return "中"
    return ""


def md_escape(value: object) -> str:
    text = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("|", r"\|").replace("\n", "<br>")
    return text.strip()


def markdown_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(md_escape(cell) for cell in row) + " |")
    return "\n".join(lines)


def article_link(title: str, url: str) -> str:
    if not url:
        return title
    safe_title = str(title or url).replace("[", "［").replace("]", "］")
    safe_url = str(url).replace(")", "%29")
    return f"[{safe_title}]({safe_url})"


def get_ordered_groups(values: Iterable[str], preferred_order: list[str]) -> list[str]:
    seen = {value for value in values if value}
    ordered = [value for value in preferred_order if value in seen]
    ordered.extend(sorted(seen - set(ordered)))
    return ordered


def sanitize_filename(value: str) -> str:
    text = re.sub(r'[\\/:*?"<>|]+', "_", value or "未分類")
    text = re.sub(r"\s+", "_", text).strip("._ ")
    return text or "未分類"

