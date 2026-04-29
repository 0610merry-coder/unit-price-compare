from __future__ import annotations

from datetime import datetime

from common import OUTPUT_DIR, article_link, ensure_csvs, markdown_table, read_articles


def _article_rows(articles, columns: list[str]) -> list[list[str]]:
    rows = []
    for _, row in articles.iterrows():
        values = [article_link(row.get("title", ""), row.get("url", ""))]
        values.extend(row.get(column, "") for column in columns)
        rows.append(values)
    return rows


def _append_article_table(lines: list[str], articles, headers: list[str], columns: list[str]) -> None:
    if articles.empty:
        lines.append("該当記事はありません。")
    else:
        lines.append(markdown_table(headers, _article_rows(articles, columns)))
    lines.append("")


def generate_dashboard_summary() -> None:
    ensure_csvs()
    articles = read_articles()
    output_path = OUTPUT_DIR / "dashboard_summary.md"

    lines = [
        "# ダッシュボード概要",
        "",
        f"生成日時: {datetime.now().isoformat(timespec='seconds')}",
        "",
        f"- 総記事数: {len(articles)}",
        "",
    ]

    lines.extend(["## role別の記事数", ""])
    role_counts = articles["role"].replace("", "未分類").value_counts().reset_index()
    role_counts.columns = ["role", "記事数"]
    lines.append(markdown_table(["role", "記事数"], role_counts.values.tolist()))
    lines.append("")

    lines.extend(["## category別の記事数", ""])
    category_counts = articles["category"].replace("", "未分類").value_counts().reset_index()
    category_counts.columns = ["category", "記事数"]
    lines.append(markdown_table(["category", "記事数"], category_counts.values.tolist()))
    lines.append("")

    cta_needs_review = articles[articles["cta_exists"].fillna("").isin(["", "なし", "要確認"])]
    lines.extend(
        [
            "## CTA未設定または要確認",
            "",
            f"対象記事数: {len(cta_needs_review)}",
            "",
        ]
    )

    high_priority = articles[articles["priority"] == "高"]
    lines.extend(["## 改善優先度「高」の記事", ""])
    _append_article_table(lines, high_priority, ["タイトル", "role", "category", "CTA", "memo"], ["role", "category", "cta_exists", "memo"])

    no_next_articles = articles[
        (articles["next_article_1"].fillna("") == "") & (articles["next_article_2"].fillna("") == "")
    ]
    lines.extend(["## 次に読ませたい記事が未入力の記事", ""])
    _append_article_table(
        lines,
        no_next_articles,
        ["タイトル", "role", "category", "priority"],
        ["role", "category", "priority"],
    )

    needs_status_review = articles[articles["status"].isin(["要修正", "統合候補"])]
    lines.extend(["## statusが「要修正」または「統合候補」の記事", ""])
    _append_article_table(
        lines,
        needs_status_review,
        ["タイトル", "status", "role", "category", "memo"],
        ["status", "role", "category", "memo"],
    )

    hub_articles = articles[articles["hub_article"].fillna("") != ""]
    lines.extend(["## hub_article が設定されている記事", ""])
    _append_article_table(
        lines,
        hub_articles,
        ["タイトル", "hub_article", "role", "category", "priority"],
        ["hub_article", "role", "category", "priority"],
    )

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        generate_dashboard_summary()
    except Exception as exc:
        print(f"dashboard_summary.md の生成に失敗しました: {exc}")
        return 1

    print("output/dashboard_summary.md を生成しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

