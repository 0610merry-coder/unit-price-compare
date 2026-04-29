from __future__ import annotations

from datetime import datetime

from common import (
    OUTPUT_DIR,
    ROLE_ORDER,
    article_link,
    ensure_csvs,
    get_ordered_groups,
    markdown_table,
    md_escape,
    read_articles,
)


def _next_articles_text(row) -> str:
    next_articles = [row.get("next_article_1", ""), row.get("next_article_2", "")]
    return "<br>".join(md_escape(value) for value in next_articles if value)


def generate_articles_map() -> None:
    ensure_csvs()
    articles = read_articles()
    output_path = OUTPUT_DIR / "articles_map.md"

    lines = [
        "# 記事マップ",
        "",
        f"生成日時: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "RSSで取得した記事一覧を、CSV上の role ごとに整理したマップです。分類・導線・優先度は人間がCSVで育てる前提です。",
        "",
    ]

    if articles.empty:
        lines.extend(["まだ記事がありません。`python update_articles.py` を実行してください。", ""])
        output_path.write_text("\n".join(lines), encoding="utf-8")
        return

    groups = get_ordered_groups(articles["role"].tolist(), ROLE_ORDER)
    for role in groups:
        role_articles = articles[articles["role"] == role]
        lines.extend([f"## {role}", ""])
        rows = []
        for _, row in role_articles.iterrows():
            rows.append(
                [
                    article_link(row["title"], row["url"]),
                    row.get("category", ""),
                    _next_articles_text(row),
                    row.get("cta_exists", ""),
                    row.get("priority", ""),
                    row.get("memo", ""),
                    row.get("status", ""),
                    row.get("hub_article", ""),
                ]
            )

        lines.append(
            markdown_table(
                [
                    "タイトル",
                    "カテゴリ",
                    "次に読ませたい記事",
                    "CTA",
                    "改善優先度",
                    "メモ",
                    "status",
                    "hub_article",
                ],
                rows,
            )
        )
        lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        generate_articles_map()
    except Exception as exc:
        print(f"articles_map.md の生成に失敗しました: {exc}")
        return 1

    print("output/articles_map.md を生成しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

