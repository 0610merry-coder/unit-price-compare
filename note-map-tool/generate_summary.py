from __future__ import annotations

from datetime import datetime

from common import OUTPUT_DIR, article_link, ensure_csvs, markdown_table, read_articles, read_edges
from generate_sitemap import (
    FUNNEL_SOURCE_ROLES,
    articles_not_reaching_paid,
    find_orphan_articles,
    hub_candidates,
    valid_edges,
)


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
    edges = read_edges()
    valid_edge_df = valid_edges(edges, set(articles["id"].fillna("")))
    output_path = OUTPUT_DIR / "dashboard_summary.md"

    cta_needs_review = articles[articles["cta_exists"].fillna("").isin(["", "なし", "要確認"])]
    high_priority = articles[articles["priority"] == "高"]
    no_next_articles = articles[
        (articles["next_article_1"].fillna("") == "") & (articles["next_article_2"].fillna("") == "")
    ]
    needs_status_review = articles[articles["status"].isin(["要修正", "統合候補"])]
    hub_articles = articles[articles["hub_article"].fillna("") != ""]
    orphan_articles = find_orphan_articles(articles, valid_edge_df)
    hubs = hub_candidates(articles, valid_edge_df)
    route_gap_articles = articles_not_reaching_paid(articles, valid_edge_df, FUNNEL_SOURCE_ROLES)

    lines = [
        "# ダッシュボード概要",
        "",
        f"生成日時: {datetime.now().isoformat(timespec='seconds')}",
        "",
        f"- 総記事数: {len(articles)}",
        f"- CTA未設定または要確認の記事数: {len(cta_needs_review)}",
        f"- 改善優先度「高」の記事数: {len(high_priority)}",
        f"- 孤立記事候補数: {len(orphan_articles)}",
        f"- ハブ記事候補数: {len(hubs)}",
        f"- 有料導線・商品記事へ到達しない入口・共感・教育記事数: {len(route_gap_articles)}",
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

    lines.extend(["## 改善優先度「高」の記事", ""])
    _append_article_table(
        lines,
        high_priority,
        ["タイトル", "role", "category", "CTA", "memo"],
        ["role", "category", "cta_exists", "memo"],
    )

    lines.extend(["## 次に読ませたい記事が未入力の記事", ""])
    _append_article_table(
        lines,
        no_next_articles,
        ["タイトル", "role", "category", "priority"],
        ["role", "category", "priority"],
    )

    lines.extend(["## CTA未設定または要確認の記事", ""])
    _append_article_table(
        lines,
        cta_needs_review,
        ["タイトル", "role", "category", "priority", "CTA"],
        ["role", "category", "priority", "cta_exists"],
    )

    lines.extend(["## statusが「要修正」または「統合候補」の記事", ""])
    _append_article_table(
        lines,
        needs_status_review,
        ["タイトル", "status", "role", "category", "memo"],
        ["status", "role", "category", "memo"],
    )

    lines.extend(["## hub_article が設定されている記事", ""])
    _append_article_table(
        lines,
        hub_articles,
        ["タイトル", "hub_article", "role", "category", "priority"],
        ["hub_article", "role", "category", "priority"],
    )

    lines.extend(["## ハブ記事候補", ""])
    if hubs.empty:
        lines.append("該当記事はありません。")
    else:
        rows = []
        for _, row in hubs.iterrows():
            rows.append(
                [
                    article_link(row.get("title", ""), row.get("url", "")),
                    row.get("role", ""),
                    row.get("category", ""),
                    row.get("outgoing_count", 0),
                    row.get("incoming_count", 0),
                    row.get("total_count", 0),
                ]
            )
        lines.append(
            markdown_table(
                ["タイトル", "role", "category", "outgoing_count", "incoming_count", "total_count"],
                rows,
            )
        )
    lines.append("")

    lines.extend(["## 孤立記事候補", ""])
    _append_article_table(
        lines,
        orphan_articles,
        ["タイトル", "role", "category", "priority", "CTA", "memo"],
        ["role", "category", "priority", "cta_exists", "memo"],
    )

    lines.extend(["## 有料導線・商品記事へ到達しない入口・共感・教育記事", ""])
    _append_article_table(
        lines,
        route_gap_articles,
        ["タイトル", "role", "category", "priority", "CTA", "memo"],
        ["role", "category", "priority", "cta_exists", "memo"],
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

