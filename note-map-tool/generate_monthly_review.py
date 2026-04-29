from __future__ import annotations

from datetime import datetime

from common import (
    OUTPUT_DIR,
    article_link,
    ensure_csvs,
    get_timezone,
    load_config,
    markdown_table,
    parse_datetime,
    read_articles,
)


def _published_in_month(value: str, year: int, month: int, timezone_name: str) -> bool:
    published_at = parse_datetime(value, timezone_name)
    if published_at is None:
        return False
    return published_at.year == year and published_at.month == month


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


def generate_monthly_review() -> None:
    ensure_csvs()
    config = load_config()
    timezone_name = config["timezone"]
    now = datetime.now(get_timezone(timezone_name))
    articles = read_articles()

    if articles.empty:
        monthly_articles = articles.copy()
    else:
        month_mask = articles["published_at"].apply(
            lambda value: _published_in_month(value, now.year, now.month, timezone_name)
        ).astype(bool)
        monthly_articles = articles[month_mask]
    cta_review_articles = monthly_articles[
        monthly_articles["cta_exists"].fillna("").isin(["", "なし", "要確認"])
    ]
    high_priority_articles = monthly_articles[monthly_articles["priority"] == "高"]
    next_month_candidates = articles[
        (articles["priority"] == "高")
        | (articles["status"].isin(["要修正", "統合候補"]))
        | (articles["cta_exists"].fillna("").isin(["", "なし", "要確認"]) & articles["role"].isin(["入口記事", "共感記事"]))
    ]

    lines = [
        "# 月次レビュー",
        "",
        f"対象月: {now.year}年{now.month:02d}月",
        f"タイムゾーン: {timezone_name}",
        "",
        "## 今月公開した記事",
        "",
    ]
    _append_article_table(
        lines,
        monthly_articles,
        ["タイトル", "published_at", "role", "category", "priority", "CTA"],
        ["published_at", "role", "category", "priority", "cta_exists"],
    )

    lines.extend(["## 今月追加された記事のrole別分類", ""])
    if monthly_articles.empty:
        lines.append("該当記事はありません。")
    else:
        role_counts = monthly_articles["role"].replace("", "未分類").value_counts().reset_index()
        role_counts.columns = ["role", "記事数"]
        lines.append(markdown_table(["role", "記事数"], role_counts.values.tolist()))
    lines.append("")

    lines.extend(["## CTA要確認の記事", ""])
    _append_article_table(
        lines,
        cta_review_articles,
        ["タイトル", "role", "category", "priority"],
        ["role", "category", "priority"],
    )

    lines.extend(["## 改善優先度が高い記事", ""])
    _append_article_table(
        lines,
        high_priority_articles,
        ["タイトル", "role", "category", "memo"],
        ["role", "category", "memo"],
    )

    lines.extend(["## 来月見直すべき記事候補", ""])
    _append_article_table(
        lines,
        next_month_candidates,
        ["タイトル", "role", "category", "priority", "status", "CTA", "memo"],
        ["role", "category", "priority", "status", "cta_exists", "memo"],
    )

    (OUTPUT_DIR / "monthly_review.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        generate_monthly_review()
    except Exception as exc:
        print(f"monthly_review.md の生成に失敗しました: {exc}")
        return 1

    print("output/monthly_review.md を生成しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
