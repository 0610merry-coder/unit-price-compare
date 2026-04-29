from __future__ import annotations

import pandas as pd

from common import (
    ARTICLES_COLUMNS,
    detect_category,
    detect_cta_exists,
    detect_priority,
    detect_role,
    ensure_csvs,
    load_config,
    make_unique_article_id,
    read_articles,
    write_articles,
)
from fetch_rss import fetch_note_rss


def build_new_article_row(article: dict[str, str], existing_ids: set[str]) -> dict[str, str]:
    title = article.get("title", "")
    summary = article.get("summary", "")
    category = detect_category(title, summary)
    role = detect_role(title, summary)
    cta_exists = detect_cta_exists(title, summary)

    return {
        "id": make_unique_article_id(article["url"], existing_ids),
        "title": title,
        "url": article["url"],
        "published_at": article.get("published_at", ""),
        "summary": summary,
        "category": category,
        "role": role,
        "paid_or_free": "",
        "cta_exists": cta_exists,
        "cta_to": "",
        "next_article_1": "",
        "next_article_2": "",
        "priority": detect_priority(role, cta_exists),
        "memo": "",
        "status": "現役",
        "hub_article": "",
    }


def update_articles_from_rss() -> tuple[int, int]:
    ensure_csvs()
    config = load_config()
    rss_articles = fetch_note_rss(config["note_rss_url"], config["timezone"])
    existing_articles = read_articles()

    existing_urls = set(existing_articles["url"].astype(str))
    existing_ids = set(existing_articles["id"].astype(str))
    new_rows: list[dict[str, str]] = []

    for article in rss_articles:
        url = article.get("url", "").strip()
        if not url or url in existing_urls:
            continue
        article["url"] = url
        new_row = build_new_article_row(article, existing_ids)
        new_rows.append(new_row)
        existing_urls.add(url)
        existing_ids.add(new_row["id"])

    if new_rows:
        new_df = pd.DataFrame(new_rows, columns=ARTICLES_COLUMNS)
        updated_articles = pd.concat([existing_articles, new_df], ignore_index=True)
        write_articles(updated_articles)

    return len(rss_articles), len(new_rows)


def main() -> int:
    try:
        fetched_count, added_count = update_articles_from_rss()
    except Exception as exc:
        print(f"articles.csv の更新に失敗しました: {exc}")
        return 1

    print(f"RSS取得件数: {fetched_count}")
    print(f"新規追加件数: {added_count}")
    if added_count == 0:
        print("既存CSVに同じURLがある記事は追加していません。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

