from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import streamlit as st

from common import ARTICLES_COLUMNS, ARTICLES_CSV, DATA_DIR, EDGES_COLUMNS, EDGES_CSV, OUTPUT_DIR, load_config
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
    "priority",
    "read_count",
    "like_count",
    "comment_count",
    "like_rate",
    "elapsed_days",
    "next_article_1",
    "next_article_2",
    "status",
    "hub_article",
    "url",
    "published_at",
    "recorded_at",
    "note_key_or_id",
    "memo",
]

CTA_REVIEW_VALUES = ["", "なし", "要確認"]
FILTER_COLUMNS = ["role", "category", "paid_or_free", "cta_exists", "priority", "status"]
ANALYZER_DIR = DATA_DIR / "analyzer"
ANALYZER_ARTICLE_COLUMNS = [
    "title",
    "url",
    "read_count",
    "like_count",
    "comment_count",
    "like_rate",
    "recorded_at",
    "date",
    "fetched_at",
    "note_key_or_id",
    "first_seen_at",
    "elapsed_days",
]
ANALYZER_HISTORY_COLUMNS = [
    "recorded_at",
    "date",
    "fetched_at",
    "total_pv",
    "total_like",
    "total_comment",
    "last_calculate_at",
]
ANALYSIS_METRIC_COLUMNS = [
    "read_count",
    "like_count",
    "comment_count",
    "like_rate",
    "like_rate_number",
    "elapsed_days",
    "recorded_at",
    "date",
    "note_key_or_id",
    "_analysis_row_id",
]
CONNECTION_EXAMPLE = """[巨乳でもレスになる？] ─→ [レスの原因理解]
                         └→ [話し合いだけでは解決しない]

[AVとセックスレス] ─→ [夫婦の日常のズレ]
                     └→ [改善の第一歩]
                     └→ [AI相談プロンプト]

[風俗に行く前にコスト計算] ─→ [比較記事まとめ]
                              └→ [有料記事]"""

BLUE_TEMPLATE_CSS = """
<style>
:root {
  --template-blue: #0017C1;
  --template-blue-2: #3460FB;
  --template-blue-3: #7096F8;
  --template-blue-soft: #E8F1FE;
  --template-panel: #F8F8FB;
  --template-slicer: #F1F1F4;
  --template-grid: #E6E6E6;
  --template-text: #000000;
  --template-muted: #626264;
}

.stApp {
  background: #FFFFFF;
  color: var(--template-text);
  font-family: Arial, "Segoe UI", sans-serif;
}

section[data-testid="stSidebar"] {
  background: var(--template-slicer);
  border-right: 1px solid var(--template-grid);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label {
  color: var(--template-text);
  font-family: Arial, "Segoe UI", sans-serif;
}

.block-container {
  max-width: 1280px;
  padding-top: 1.25rem;
  padding-bottom: 2rem;
}

.template-header {
  background: linear-gradient(90deg, var(--template-blue), var(--template-blue-2));
  border-radius: 12px;
  color: #FFFFFF;
  padding: 18px 22px;
  margin-bottom: 18px;
  box-shadow: 0 2px 8px rgba(0, 23, 193, 0.16);
}

.template-header .eyebrow {
  font-size: 11px;
  letter-spacing: 0;
  opacity: 0.82;
  margin-bottom: 4px;
}

.template-header h1 {
  color: #FFFFFF;
  font-size: 28px;
  line-height: 1.25;
  margin: 0;
  font-family: Arial, "Segoe UI", sans-serif;
  font-weight: 700;
}

h2, h3 {
  color: var(--template-text);
  font-family: Arial, "Segoe UI", sans-serif;
  font-weight: 700;
}

div[data-testid="stMetric"] {
  background: var(--template-panel);
  border: 1px solid var(--template-grid);
  border-left: 4px solid var(--template-blue-2);
  border-radius: 12px;
  padding: 12px 14px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
}

div[data-testid="stMetricLabel"] p {
  color: var(--template-muted);
  font-size: 12px;
}

div[data-testid="stMetricValue"] {
  color: var(--template-text);
  font-family: Arial, "Segoe UI", sans-serif;
  font-weight: 700;
}

div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
  border: 1px solid var(--template-grid);
  border-radius: 12px;
  overflow: hidden;
  background: #FFFFFF;
}

button[kind="primary"],
button[kind="secondary"],
.stButton > button {
  border-radius: 8px;
  border: 1px solid var(--template-blue);
  background: var(--template-blue);
  color: #FFFFFF;
}

.stButton > button:hover {
  border-color: #000060;
  background: #000060;
  color: #FFFFFF;
}

div[data-baseweb="select"] > div {
  border-radius: 8px;
  border-color: #949494;
  background: #FFFFFF;
}

div[data-testid="stAlert"] {
  border-radius: 12px;
  border-color: var(--template-grid);
}

hr {
  border-color: var(--template-grid);
}
</style>
"""


def _normalize_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    normalized = df.copy()
    for column in columns:
        if column not in normalized.columns:
            normalized[column] = ""
    return normalized.fillna("").astype(str)


def _extract_date_from_filename(path: Path) -> pd.Timestamp:
    match = re.search(r"(\d{4}-\d{2}-\d{2})", path.name)
    if match:
        parsed = pd.to_datetime(match.group(1), errors="coerce")
        if not pd.isna(parsed):
            return parsed
    return pd.Timestamp.fromtimestamp(path.stat().st_mtime)


def analyzer_search_dirs() -> list[Path]:
    dirs = [ANALYZER_DIR, DATA_DIR]
    return [path for index, path in enumerate(dirs) if path.exists() and path not in dirs[:index]]


def find_latest_analyzer_file(pattern: str) -> Path | None:
    candidates: list[Path] = []
    for directory in analyzer_search_dirs():
        candidates.extend(directory.glob(pattern))
    if not candidates:
        return None
    return max(candidates, key=lambda path: (_extract_date_from_filename(path), path.stat().st_mtime))


def analyzer_cache_signature() -> tuple[tuple[str, float], ...]:
    files: list[Path] = []
    for directory in analyzer_search_dirs():
        files.extend(directory.glob("note-analyzer-*.csv"))
    return tuple(sorted((str(path), path.stat().st_mtime) for path in files))


def parse_like_rate(value: object) -> float | None:
    text = str(value or "").strip().replace("%", "")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def extract_note_key_from_url(url: object) -> str:
    text = str(url or "").strip()
    match = re.search(r"/n/([^/?#]+)", text)
    if match:
        return match.group(1)
    return ""


def normalize_match_value(value: object) -> str:
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value or "").strip()).lower()


def apply_blue_template_design() -> None:
    st.markdown(BLUE_TEMPLATE_CSS, unsafe_allow_html=True)


def show_app_header() -> None:
    st.markdown(
        """
        <div class="template-header">
          <div class="eyebrow">NOTE MAP DASHBOARD</div>
          <h1>note記事マップ ダッシュボード</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )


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


@st.cache_data
def load_analyzer_article_data(file_path: str | None, file_mtime: float | None) -> pd.DataFrame:
    if not file_path:
        return pd.DataFrame(columns=ANALYZER_ARTICLE_COLUMNS)
    analyzer_articles = pd.read_csv(file_path, dtype=str, encoding="utf-8-sig").fillna("")
    analyzer_articles = _normalize_columns(analyzer_articles, ANALYZER_ARTICLE_COLUMNS)
    return prepare_analyzer_articles(analyzer_articles)


@st.cache_data
def load_analyzer_history_data(file_path: str | None, file_mtime: float | None) -> pd.DataFrame:
    if not file_path:
        return pd.DataFrame(columns=ANALYZER_HISTORY_COLUMNS)
    history = pd.read_csv(file_path, dtype=str, encoding="utf-8-sig").fillna("")
    history = _normalize_columns(history, ANALYZER_HISTORY_COLUMNS)
    return prepare_analyzer_history(history)


def _mtime(path: Path) -> float | None:
    return path.stat().st_mtime if path.exists() else None


def prepare_analyzer_articles(df: pd.DataFrame) -> pd.DataFrame:
    prepared = df.copy()
    for column in ["read_count", "like_count", "comment_count", "elapsed_days"]:
        prepared[column] = pd.to_numeric(prepared[column], errors="coerce")
    prepared["like_rate_number"] = prepared["like_rate"].apply(parse_like_rate)
    prepared["_recorded_sort"] = pd.to_datetime(
        prepared["recorded_at"].where(prepared["recorded_at"] != "", prepared["date"]),
        errors="coerce",
    )
    prepared["_analysis_match_key"] = prepared.apply(make_analysis_match_key, axis=1)
    return prepared


def prepare_analyzer_history(df: pd.DataFrame) -> pd.DataFrame:
    prepared = df.copy()
    for column in ["total_pv", "total_like", "total_comment"]:
        prepared[column] = pd.to_numeric(prepared[column], errors="coerce")
    prepared["date"] = pd.to_datetime(prepared["date"], errors="coerce")
    return prepared.sort_values("date")


def make_analysis_match_key(row: pd.Series) -> str:
    note_key = normalize_match_value(row.get("note_key_or_id", ""))
    if note_key:
        return f"key:{note_key}"
    url = normalize_match_value(row.get("url", ""))
    if url:
        return f"url:{url}"
    return f"title:{normalize_match_value(row.get('title', ''))}"


def analysis_match_candidates(row: pd.Series) -> list[str]:
    candidates: list[str] = []
    note_key = normalize_match_value(row.get("note_key_or_id", ""))
    if note_key:
        candidates.append(f"key:{note_key}")

    url = normalize_match_value(row.get("url", ""))
    if url:
        candidates.append(f"url:{url}")

    title = normalize_match_value(row.get("title", ""))
    if title:
        candidates.append(f"title:{title}")

    return candidates


def latest_analyzer_articles(analyzer_articles: pd.DataFrame) -> pd.DataFrame:
    if analyzer_articles.empty:
        return analyzer_articles.copy()
    latest = analyzer_articles.sort_values("_recorded_sort").drop_duplicates("_analysis_match_key", keep="last")
    return latest.reset_index(drop=True).assign(_analysis_row_id=lambda df: df.index.astype(str))


def article_match_candidates(row: pd.Series) -> list[str]:
    candidates: list[str] = []
    article_note_key = normalize_match_value(row.get("note_key_or_id", ""))
    if not article_note_key:
        article_note_key = normalize_match_value(extract_note_key_from_url(row.get("url", "")))
    if article_note_key:
        candidates.append(f"key:{article_note_key}")

    url = normalize_match_value(row.get("url", ""))
    if url:
        candidates.append(f"url:{url}")

    title = normalize_match_value(row.get("title", ""))
    if title:
        candidates.append(f"title:{title}")

    return candidates


def merge_articles_with_analysis(articles: pd.DataFrame, latest_analysis: pd.DataFrame) -> pd.DataFrame:
    merged = articles.copy()
    for column in ANALYSIS_METRIC_COLUMNS:
        if column not in merged.columns:
            merged[column] = pd.NA

    if not latest_analysis.empty:
        analysis_by_key = {}
        for _, row in latest_analysis.iterrows():
            for candidate in analysis_match_candidates(row):
                if candidate and candidate not in analysis_by_key:
                    analysis_by_key[candidate] = row

        for index, article_row in merged.iterrows():
            matched_row = None
            for candidate in article_match_candidates(article_row):
                if candidate in analysis_by_key:
                    matched_row = analysis_by_key[candidate]
                    break
            if matched_row is None:
                continue

            for column in ANALYSIS_METRIC_COLUMNS:
                if column in matched_row.index:
                    merged.at[index, column] = matched_row[column]

    for column in ["read_count", "like_count", "comment_count", "elapsed_days", "like_rate_number"]:
        merged[column] = pd.to_numeric(merged[column], errors="coerce")

    return merged


def unmatched_analyzer_articles(latest_analysis: pd.DataFrame, merged_articles: pd.DataFrame) -> pd.DataFrame:
    if latest_analysis.empty:
        return latest_analysis.copy()
    matched_ids = set(merged_articles["_analysis_row_id"].dropna().astype(str))
    return latest_analysis[~latest_analysis["_analysis_row_id"].astype(str).isin(matched_ids)].copy()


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


def show_article_sections(articles: pd.DataFrame, edges: pd.DataFrame, all_articles: pd.DataFrame | None = None) -> None:
    title_lookup_articles = all_articles if all_articles is not None else articles

    st.subheader("記事一覧（パフォーマンス統合）")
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
    connection_table = build_connection_table(edges, title_lookup_articles)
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


def apply_analysis_filters(merged_articles: pd.DataFrame) -> pd.DataFrame:
    filtered = merged_articles.copy()
    columns = st.columns(4)
    for ui_column, filter_column in zip(columns, ["role", "category", "cta_exists", "priority"]):
        values = sorted(value for value in filtered[filter_column].fillna("").astype(str).unique() if value)
        if filtered[filter_column].fillna("").eq("").any():
            values.append("(空欄)")
        selected = ui_column.multiselect(filter_column, values, key=f"analysis_filter_{filter_column}")
        if selected:
            filtered = filtered[filtered[filter_column].fillna("").isin(selected_filter_values(selected))]
    return filtered


def show_analysis_status(
    article_file: Path | None,
    history_file: Path | None,
    analyzer_articles: pd.DataFrame,
    latest_analysis: pd.DataFrame,
    analyzer_history: pd.DataFrame,
) -> None:
    st.subheader("分析CSVの読み込み状態")
    latest_record_date = ""
    if not latest_analysis.empty and latest_analysis["_recorded_sort"].notna().any():
        latest_record_date = str(latest_analysis["_recorded_sort"].max().date())
    elif not analyzer_history.empty and analyzer_history["date"].notna().any():
        latest_record_date = str(analyzer_history["date"].max().date())

    status_rows = pd.DataFrame(
        [
            {"項目": "記事別分析CSV", "値": article_file.name if article_file else "分析CSVが見つかりません"},
            {"項目": "全体履歴CSV", "値": history_file.name if history_file else "分析CSVが見つかりません"},
            {"項目": "記事別分析データの件数", "値": len(analyzer_articles)},
            {"項目": "最新スナップショットの記事数", "値": len(latest_analysis)},
            {"項目": "全体履歴データの件数", "値": len(analyzer_history)},
            {"項目": "最新の記録日", "値": latest_record_date},
        ]
    ).astype(str)
    st.dataframe(status_rows, use_container_width=True, hide_index=True)


def safe_int(value: object) -> int:
    numeric_value = pd.to_numeric(value, errors="coerce")
    if pd.isna(numeric_value):
        return 0
    return int(numeric_value)


def show_analysis_kpis(
    latest_analysis: pd.DataFrame,
    analyzer_history: pd.DataFrame,
    merged_articles: pd.DataFrame,
) -> None:
    latest_total_pv = latest_total_like = latest_total_comment = 0
    pv_delta = like_delta = comment_delta = None

    if not analyzer_history.empty:
        clean_history = analyzer_history.dropna(subset=["date"]).sort_values("date")
        if not clean_history.empty:
            latest = clean_history.iloc[-1]
            latest_total_pv = safe_int(latest.get("total_pv"))
            latest_total_like = safe_int(latest.get("total_like"))
            latest_total_comment = safe_int(latest.get("total_comment"))
            if len(clean_history) >= 2:
                previous = clean_history.iloc[-2]
                pv_delta = safe_int(latest.get("total_pv")) - safe_int(previous.get("total_pv"))
                like_delta = safe_int(latest.get("total_like")) - safe_int(previous.get("total_like"))
                comment_delta = safe_int(latest.get("total_comment")) - safe_int(previous.get("total_comment"))

    highest_title = "データなし"
    highest_delta = None
    if not latest_analysis.empty and latest_analysis["read_count"].notna().any():
        top_row = latest_analysis.sort_values("read_count", ascending=False).iloc[0]
        highest_title = str(top_row.get("title", "データなし"))[:28]
        highest_delta = f"{safe_int(top_row.get('read_count'))} PV"

    average_like_rate = latest_analysis["like_rate_number"].dropna().mean() if not latest_analysis.empty else None
    high_pv_cta_count = len(high_pv_cta_review_articles(merged_articles))

    columns = st.columns(6)
    columns[0].metric("最新総PV", latest_total_pv, delta=pv_delta)
    columns[1].metric("最新総スキ", latest_total_like, delta=like_delta)
    columns[2].metric("最新総コメント", latest_total_comment, delta=comment_delta)
    columns[3].metric("最高PV記事", highest_title, delta=highest_delta)
    columns[4].metric("平均スキ率", f"{average_like_rate:.1f}%" if pd.notna(average_like_rate) else "データなし")
    columns[5].metric("CTA要確認の高PV記事", high_pv_cta_count)


def high_pv_cta_review_articles(merged_articles: pd.DataFrame) -> pd.DataFrame:
    with_read_count = merged_articles.dropna(subset=["read_count"]).copy()
    if with_read_count.empty:
        return with_read_count
    threshold = with_read_count["read_count"].quantile(0.70)
    return with_read_count[
        (with_read_count["read_count"] >= threshold)
        & (with_read_count["cta_exists"].fillna("").isin(["", "要確認"]))
    ].copy()


def show_history_chart(analyzer_history: pd.DataFrame) -> None:
    st.subheader("アカウント全体の推移")
    if analyzer_history.empty:
        st.info("全体履歴CSVが見つかりません。")
        return

    chart_data = analyzer_history.dropna(subset=["date"]).copy()
    chart_data = chart_data.set_index("date")[["total_pv", "total_like", "total_comment"]]
    if chart_data.empty:
        st.info("グラフ化できる履歴データがありません。")
        return
    st.line_chart(chart_data)


def show_analysis_sections(
    merged_articles: pd.DataFrame,
    latest_analysis: pd.DataFrame,
    analyzer_articles: pd.DataFrame,
    analyzer_history: pd.DataFrame,
    analyzer_article_file: Path | None,
    analyzer_history_file: Path | None,
) -> None:
    st.header("分析データ")

    show_analysis_status(
        analyzer_article_file,
        analyzer_history_file,
        analyzer_articles,
        latest_analysis,
        analyzer_history,
    )

    if analyzer_articles.empty and analyzer_history.empty:
        st.info("分析CSVが見つかりません。data/analyzer/ または data/ に note-analyzer-*.csv を配置してください。")
        return

    show_analysis_kpis(latest_analysis, analyzer_history, merged_articles)
    show_history_chart(analyzer_history)

    st.subheader("高PV記事 上位20件")
    high_pv = merged_articles.dropna(subset=["read_count"]).sort_values("read_count", ascending=False).head(20)
    st.dataframe(
        dataframe_columns(
            high_pv,
            ["title", "read_count", "like_count", "like_rate", "role", "category", "cta_exists", "priority"],
        ),
        use_container_width=True,
    )

    st.subheader("高PVなのにCTA要確認の記事")
    st.dataframe(
        dataframe_columns(
            high_pv_cta_review_articles(merged_articles),
            ["title", "read_count", "like_count", "like_rate", "role", "category", "cta_exists", "priority", "url", "memo"],
        ),
        use_container_width=True,
    )

    st.subheader("スキ率が高い記事 上位20件")
    high_like_rate = merged_articles[
        (merged_articles["read_count"].fillna(0) >= 10) & merged_articles["like_rate_number"].notna()
    ].sort_values("like_rate_number", ascending=False).head(20)
    st.dataframe(
        dataframe_columns(
            high_like_rate,
            ["title", "read_count", "like_count", "like_rate", "role", "category", "cta_exists", "priority"],
        ),
        use_container_width=True,
    )

    st.subheader("分析CSVにあるが記事マップに未登録の記事")
    unregistered = unmatched_analyzer_articles(latest_analysis, merged_articles)
    st.dataframe(
        dataframe_columns(
            unregistered,
            ["title", "read_count", "like_count", "comment_count", "like_rate", "note_key_or_id"],
        ),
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
    apply_blue_template_design()
    show_app_header()

    if st.sidebar.button("CSVを再読み込み"):
        st.cache_data.clear()
        st.rerun()

    if not ARTICLES_CSV.exists():
        st.error("data/articles.csv が見つかりません。先に `python update_articles.py` を実行してください。")
        st.stop()

    articles = load_articles_data(_mtime(ARTICLES_CSV))
    edges = load_edges_data(_mtime(EDGES_CSV))
    analyzer_article_file = find_latest_analyzer_file("note-analyzer-articles-*.csv")
    analyzer_history_file = find_latest_analyzer_file("note-analyzer-history-*.csv")
    analyzer_articles = load_analyzer_article_data(
        str(analyzer_article_file) if analyzer_article_file else None,
        _mtime(analyzer_article_file) if analyzer_article_file else None,
    )
    analyzer_history = load_analyzer_history_data(
        str(analyzer_history_file) if analyzer_history_file else None,
        _mtime(analyzer_history_file) if analyzer_history_file else None,
    )
    latest_analysis = latest_analyzer_articles(analyzer_articles)
    merged_articles = merge_articles_with_analysis(articles, latest_analysis)
    filtered_articles = add_sidebar_filters(merged_articles)

    show_kpis(merged_articles, edges)
    st.divider()

    show_article_sections(filtered_articles, edges, merged_articles)
    st.divider()

    show_analysis_sections(
        merged_articles,
        latest_analysis,
        analyzer_articles,
        analyzer_history,
        analyzer_article_file,
        analyzer_history_file,
    )
    st.divider()

    show_sitemap_outputs()


if __name__ == "__main__":
    main()
