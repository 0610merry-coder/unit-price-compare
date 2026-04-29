from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from common import ARTICLES_COLUMNS, ARTICLES_CSV, EDGES_COLUMNS, EDGES_CSV, OUTPUT_DIR, load_config
from generate_sitemap import (
    FUNNEL_SOURCE_ROLES,
    articles_not_reaching_paid,
    find_orphan_articles,
    hub_candidates,
    valid_edges,
)


DISPLAY_COLUMNS = [
    "title",
    "role",
    "category",
    "paid_or_free",
    "cta_exists",
    "cta_to",
    "next_article_1",
    "next_article_2",
    "priority",
    "status",
    "hub_article",
    "url",
    "published_at",
    "memo",
]

CTA_REVIEW_VALUES = ["", "なし", "要確認"]
FILTER_COLUMNS = ["role", "category", "paid_or_free", "cta_exists", "priority", "status"]
CONNECTION_EXAMPLE = """[巨乳でもレスになる？] ─→ [レスの原因理解]
                         └→ [話し合いだけでは解決しない]

[AVとセックスレス] ─→ [夫婦の日常のズレ]
                     └→ [改善の第一歩]
                     └→ [AI相談プロンプト]

[風俗に行く前にコスト計算] ─→ [比較記事まとめ]
                              └→ [有料記事]"""


def _normalize_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    normalized = df.copy()
    for column in columns:
        if column not in normalized.columns:
            normalized[column] = ""
    return normalized.fillna("").astype(str)


@st.cache_data
def load_articles_data(file_mtime: float | None) -> pd.DataFrame:
    if not ARTICLES_CSV.exists():
        return pd.DataFrame(columns=ARTICLES_COLUMNS)
    articles = pd.read_csv(ARTICLES_CSV, dtype=str, encoding="utf-8-sig").fillna("")
    return _normalize_columns(articles, ARTICLES_COLUMNS)


@st.cache_data
def load_edges_data(file_mtime: float | None) -> pd.DataFrame:
    if not EDGES_CSV.exists():
        return pd.DataFrame(columns=EDGES_COLUMNS)
    edges = pd.read_csv(EDGES_CSV, dtype=str, encoding="utf-8-sig").fillna("")
    return _normalize_columns(edges, EDGES_COLUMNS)


def _mtime(path: Path) -> float | None:
    return path.stat().st_mtime if path.exists() else None


def selected_filter_values(selected: list[str]) -> list[str]:
    return ["" if value == "(空欄)" else value for value in selected]


def add_sidebar_filters(articles: pd.DataFrame) -> pd.DataFrame:
    filtered = articles.copy()
    st.sidebar.header("フィルタ")

    for column in FILTER_COLUMNS:
        values = sorted(value for value in filtered[column].fillna("").unique() if value)
        if (filtered[column].fillna("") == "").any():
            values.append("(空欄)")
        selected = st.sidebar.multiselect(column, values)
        if selected:
            filtered = filtered[filtered[column].fillna("").isin(selected_filter_values(selected))]

    return filtered


def current_month_articles(articles: pd.DataFrame) -> pd.DataFrame:
    config = load_config()
    timezone_name = config.get("timezone") or "Asia/Tokyo"

    try:
        published_at = pd.to_datetime(articles["published_at"], errors="coerce", utc=True)
        local_published_at = published_at.dt.tz_convert(timezone_name)
        now = pd.Timestamp.now(tz=timezone_name)
    except Exception:
        published_at = pd.to_datetime(articles["published_at"], errors="coerce", utc=True)
        local_published_at = published_at.dt.tz_convert("Asia/Tokyo")
        now = pd.Timestamp.now(tz="Asia/Tokyo")

    mask = (local_published_at.dt.year == now.year) & (local_published_at.dt.month == now.month)
    return articles[mask.fillna(False)].copy()


def count_orphan_candidates(articles: pd.DataFrame, edges: pd.DataFrame) -> int:
    article_ids = set(articles["id"].fillna(""))
    valid_edge_df = valid_edges(edges, article_ids)
    return len(find_orphan_articles(articles, valid_edge_df))


def dataframe_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    return df[[column for column in columns if column in df.columns]].copy()


def show_kpis(articles: pd.DataFrame, edges: pd.DataFrame) -> None:
    cta_review_count = len(articles[articles["cta_exists"].fillna("").isin(CTA_REVIEW_VALUES)])
    high_priority_count = len(articles[articles["priority"] == "高"])
    monthly_count = len(current_month_articles(articles))
    orphan_count = count_orphan_candidates(articles, edges)
    hub_count = len(articles[articles["hub_article"].fillna("") != ""])

    columns = st.columns(6)
    columns[0].metric("総記事数", len(articles))
    columns[1].metric("CTA要確認", cta_review_count)
    columns[2].metric("優先度 高", high_priority_count)
    columns[3].metric("今月公開", monthly_count)
    columns[4].metric("孤立候補", orphan_count)
    columns[5].metric("ハブ記事", hub_count)


def show_count_charts(articles: pd.DataFrame) -> None:
    left, right = st.columns(2)

    with left:
        st.subheader("role別の記事数")
        role_counts = articles["role"].replace("", "未分類").value_counts().rename("記事数")
        if role_counts.empty:
            st.info("表示できる記事がありません。")
        else:
            st.bar_chart(role_counts)

    with right:
        st.subheader("category別の記事数")
        category_counts = articles["category"].replace("", "未分類").value_counts().rename("記事数")
        if category_counts.empty:
            st.info("表示できる記事がありません。")
        else:
            st.bar_chart(category_counts)
            st.dataframe(category_counts.reset_index().rename(columns={"index": "category"}), use_container_width=True)


def build_connection_table(edges: pd.DataFrame, articles: pd.DataFrame) -> pd.DataFrame:
    if edges.empty:
        return pd.DataFrame(columns=["source_title", "relation_type", "target_title", "strength", "memo"])

    title_by_id = {
        str(row["id"]).strip(): str(row["title"]).strip()
        for _, row in articles.iterrows()
        if str(row.get("id", "")).strip()
    }
    rows = []

    for _, edge in edges.iterrows():
        source_id = str(edge.get("source_id", "")).strip()
        target_id = str(edge.get("target_id", "")).strip()
        if not source_id and not target_id:
            continue

        source_title = title_by_id.get(source_id, source_id or "未設定")
        target_title = title_by_id.get(target_id, target_id or "未設定")
        rows.append(
            {
                "source_title": f"[{source_title}]",
                "relation_type": edge.get("relation_type", ""),
                "target_title": f"[{target_title}]",
                "strength": edge.get("strength", ""),
                "memo": edge.get("memo", ""),
            }
        )

    return pd.DataFrame(rows, columns=["source_title", "relation_type", "target_title", "strength", "memo"])


def show_article_sections(articles: pd.DataFrame, edges: pd.DataFrame) -> None:
    st.subheader("記事一覧")
    st.dataframe(dataframe_columns(articles, DISPLAY_COLUMNS), use_container_width=True)

    show_count_charts(articles)

    st.subheader("CTA未設定・要確認の記事")
    cta_review_articles = articles[articles["cta_exists"].fillna("").isin(CTA_REVIEW_VALUES)]
    st.dataframe(
        dataframe_columns(cta_review_articles, ["title", "role", "category", "priority", "cta_exists", "cta_to", "url"]),
        use_container_width=True,
    )

    st.subheader("改善優先度が高い記事")
    high_priority_articles = articles[articles["priority"] == "高"]
    st.dataframe(
        dataframe_columns(
            high_priority_articles,
            ["title", "role", "category", "cta_exists", "next_article_1", "next_article_2", "url", "memo"],
        ),
        use_container_width=True,
    )

    st.subheader("今月公開した記事")
    st.dataframe(
        dataframe_columns(
            current_month_articles(articles),
            ["title", "published_at", "role", "category", "cta_exists", "priority", "url"],
        ),
        use_container_width=True,
    )

    st.subheader("記事接続イメージ")
    connection_table = build_connection_table(edges, articles)
    if connection_table.empty:
        st.info("まだ記事間の接続が設定されていません。data/edges.csv に source_id と target_id を追加してください。")
    else:
        st.dataframe(connection_table, use_container_width=True)

    st.markdown("#### 接続関係の考え方")
    st.code(CONNECTION_EXAMPLE, language="text")

    article_ids = set(articles["id"].fillna(""))
    valid_edge_df = valid_edges(edges, article_ids)

    st.subheader("ハブ記事候補")
    hubs = hub_candidates(articles, valid_edge_df)
    if hubs.empty:
        st.info("ハブ記事候補はありません。")
    else:
        st.dataframe(hubs, use_container_width=True)

    st.subheader("孤立記事候補")
    st.dataframe(
        dataframe_columns(
            find_orphan_articles(articles, valid_edge_df),
            ["title", "url", "role", "category", "priority", "cta_exists", "memo"],
        ),
        use_container_width=True,
    )

    st.subheader("商品記事・有料導線記事へ到達しない入口・共感・教育記事")
    route_gap_articles = articles_not_reaching_paid(articles, valid_edge_df, FUNNEL_SOURCE_ROLES)
    st.dataframe(
        dataframe_columns(route_gap_articles, ["title", "url", "role", "category", "priority", "cta_exists", "memo"]),
        use_container_width=True,
    )


def show_markdown_output(label: str, path: Path) -> None:
    st.subheader(label)
    if not path.exists():
        st.info(f"{path.name} はまだ生成されていません。")
        return
    st.markdown(path.read_text(encoding="utf-8"))


def show_sitemap_outputs() -> None:
    st.header("サイトマップ出力")
    show_markdown_output("sitemap.md", OUTPUT_DIR / "sitemap.md")
    show_markdown_output("orphan_articles.md", OUTPUT_DIR / "orphan_articles.md")
    show_markdown_output("gap_report.md", OUTPUT_DIR / "gap_report.md")
    show_markdown_output("hub_articles.md", OUTPUT_DIR / "hub_articles.md")


def main() -> None:
    st.set_page_config(page_title="note記事マップ ダッシュボード", layout="wide")
    st.title("note記事マップ ダッシュボード")

    if st.sidebar.button("CSVを再読み込み"):
        st.cache_data.clear()
        st.rerun()

    if not ARTICLES_CSV.exists():
        st.error("data/articles.csv が見つかりません。先に `python update_articles.py` を実行してください。")
        st.stop()

    articles = load_articles_data(_mtime(ARTICLES_CSV))
    edges = load_edges_data(_mtime(EDGES_CSV))
    filtered_articles = add_sidebar_filters(articles)

    show_kpis(articles, edges)
    st.divider()

    show_article_sections(filtered_articles, edges)
    st.divider()

    show_sitemap_outputs()


if __name__ == "__main__":
    main()

