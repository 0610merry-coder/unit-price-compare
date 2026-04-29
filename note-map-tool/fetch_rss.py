from __future__ import annotations

from typing import Any

try:
    import feedparser
except ImportError as exc:  # pragma: no cover - depends on local environment
    raise SystemExit(
        "feedparser が見つかりません。先に `pip install -r requirements.txt` を実行してください。"
    ) from exc

from common import clean_html_text, format_datetime, load_config


def _get_entry_url(entry: Any) -> str:
    if entry.get("link"):
        return str(entry.get("link")).strip()
    for link in entry.get("links", []):
        href = link.get("href")
        if href:
            return str(href).strip()
    return ""


def _get_entry_date(entry: Any, timezone_name: str) -> str:
    for key in ("published_parsed", "updated_parsed", "created_parsed"):
        if entry.get(key):
            return format_datetime(entry.get(key), timezone_name)
    for key in ("published", "updated", "created"):
        if entry.get(key):
            return format_datetime(entry.get(key), timezone_name)
    return ""


def fetch_note_rss(rss_url: str, timezone_name: str = "Asia/Tokyo") -> list[dict[str, str]]:
    if not rss_url:
        raise ValueError("RSS URL が config.yml に設定されていません。")

    parsed_feed = feedparser.parse(rss_url)
    entries = parsed_feed.get("entries", [])

    if parsed_feed.get("bozo") and not entries:
        error = parsed_feed.get("bozo_exception")
        raise RuntimeError(f"RSSを取得できませんでした: {error}")

    articles: list[dict[str, str]] = []
    for entry in entries:
        title = clean_html_text(entry.get("title", ""))
        url = _get_entry_url(entry)
        if not url:
            continue

        articles.append(
            {
                "title": title,
                "url": url,
                "published_at": _get_entry_date(entry, timezone_name),
                "summary": clean_html_text(
                    entry.get("summary")
                    or entry.get("description")
                    or entry.get("subtitle")
                    or ""
                ),
            }
        )

    return articles


def main() -> int:
    config = load_config()
    rss_url = config["note_rss_url"]
    timezone_name = config["timezone"]

    try:
        articles = fetch_note_rss(rss_url, timezone_name)
    except Exception as exc:
        print(f"RSS取得に失敗しました: {exc}")
        return 1

    print(f"RSSから {len(articles)} 件の記事を取得しました。")
    for article in articles[:10]:
        print(f"- {article['title']} ({article['url']})")
    if len(articles) > 10:
        print(f"...ほか {len(articles) - 10} 件")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

