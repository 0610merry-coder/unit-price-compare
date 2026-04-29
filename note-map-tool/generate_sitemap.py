from __future__ import annotations

import re
from collections import Counter, defaultdict

import pandas as pd

from common import (
    OUTPUT_DIR,
    ROLE_CLASS_MAP,
    THEME_MAPS_DIR,
    article_link,
    ensure_csvs,
    markdown_table,
    read_articles,
    read_edges,
    sanitize_filename,
)


CLASS_DEFS = [
    "classDef entry fill:#E3F2FD,stroke:#1E88E5,color:#000;",
    "classDef empathy fill:#E0F7FA,stroke:#00ACC1,color:#000;",
    "classDef education fill:#FFF8E1,stroke:#F9A825,color:#000;",
    "classDef action fill:#E8F5E9,stroke:#43A047,color:#000;",
    "classDef lead fill:#FFF3E0,stroke:#FB8C00,color:#000;",
    "classDef product fill:#FFEBEE,stroke:#E53935,color:#000;",
    "classDef unknown fill:#F5F5F5,stroke:#9E9E9E,color:#000;",
]

PAID_DESTINATION_ROLES = {"有料導線記事", "商品記事"}
FUNNEL_SOURCE_ROLES = {"入口記事", "共感記事", "教育記事"}


def safe_mermaid_id(value: str) -> str:
    text = re.sub(r"[^0-9A-Za-z_]", "_", str(value or ""))
    text = re.sub(r"_+", "_", text).strip("_")
    if not text:
        text = "ARTICLE"
    if text[0].isdigit():
        text = f"A_{text}"
    return text


def escape_node_label(value: str) -> str:
    text = str(value or "")
    text = text.replace("\\", "\\\\")
    text = text.replace('"', "#quot;")
    text = text.replace("[", "［").replace("]", "］")
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")
    return text


def escape_edge_label(value: str) -> str:
    text = str(value or "")
    text = re.sub(r"[\r\n]+", " ", text)
    text = text.replace("|", "／").replace("<", "＜").replace(">", "＞")
    return text.strip()


def get_node_id_map(articles: pd.DataFrame) -> dict[str, str]:
    node_ids: dict[str, str] = {}
    used: set[str] = set()

    for index, row in articles.iterrows():
        raw_id = str(row.get("id", "")).strip()
        if not raw_id:
            raw_id = f"ARTICLE_{index + 1}"

        node_id = safe_mermaid_id(raw_id)
        base_node_id = node_id
        suffix = 2
        while node_id in used:
            node_id = f"{base_node_id}_{suffix}"
            suffix += 1

        used.add(node_id)
        node_ids[raw_id] = node_id

    return node_ids


def valid_edges(edges: pd.DataFrame, article_ids: set[str]) -> pd.DataFrame:
    if edges.empty:
        return edges.copy()

    normalized = edges.copy()
    normalized["source_id"] = normalized["source_id"].fillna("").astype(str).str.strip()
    normalized["target_id"] = normalized["target_id"].fillna("").astype(str).str.strip()

    has_connection = (normalized["source_id"] != "") & (normalized["target_id"] != "")
    known_articles = normalized["source_id"].isin(article_ids) & normalized["target_id"].isin(article_ids)
    return normalized[has_connection & known_articles].copy()


def invalid_edge_rows(edges: pd.DataFrame, article_ids: set[str]) -> list[list[str]]:
    rows = []
    if edges.empty:
        return rows

    for _, edge in edges.iterrows():
        source_id = str(edge.get("source_id", "")).strip()
        target_id = str(edge.get("target_id", "")).strip()
        if not source_id and not target_id:
            continue
        if source_id not in article_ids or target_id not in article_ids:
            rows.append(
                [
                    source_id,
                    target_id,
                    edge.get("relation_type", ""),
                    edge.get("strength", ""),
                    "source_id または target_id が articles.csv に存在しません",
                ]
            )
    return rows


def build_graph(edges: pd.DataFrame) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = defaultdict(set)
    for _, edge in edges.iterrows():
        source_id = str(edge.get("source_id", "")).strip()
        target_id = str(edge.get("target_id", "")).strip()
        if source_id and target_id:
            graph[source_id].add(target_id)
    return graph


def reaches_paid_or_product(start_id: str, graph: dict[str, set[str]], roles: dict[str, str]) -> bool:
    stack = list(graph.get(start_id, set()))
    visited: set[str] = set()

    while stack:
        article_id = stack.pop()
        if article_id in visited:
            continue
        visited.add(article_id)

        if roles.get(article_id) in PAID_DESTINATION_ROLES:
            return True

        stack.extend(graph.get(article_id, set()) - visited)

    return False


def find_orphan_articles(articles: pd.DataFrame, edges: pd.DataFrame) -> pd.DataFrame:
    connected_ids = set(edges["source_id"].fillna("")) | set(edges["target_id"].fillna(""))
    if not connected_ids:
        return articles.copy()
    return articles[~articles["id"].isin(connected_ids)].copy()


def hub_candidates(articles: pd.DataFrame, edges: pd.DataFrame) -> pd.DataFrame:
    source_counts = Counter(edges["source_id"].fillna(""))
    target_counts = Counter(edges["target_id"].fillna(""))
    rows = []

    for _, row in articles.iterrows():
        article_id = str(row.get("id", "")).strip()
        if not article_id:
            continue

        outgoing_count = source_counts.get(article_id, 0)
        incoming_count = target_counts.get(article_id, 0)
        total_count = outgoing_count + incoming_count
        if outgoing_count >= 3 or incoming_count >= 3 or total_count >= 4:
            rows.append(
                {
                    "title": row.get("title", ""),
                    "url": row.get("url", ""),
                    "role": row.get("role", ""),
                    "category": row.get("category", ""),
                    "outgoing_count": outgoing_count,
                    "incoming_count": incoming_count,
                    "total_count": total_count,
                }
            )

    return pd.DataFrame(
        rows,
        columns=[
            "title",
            "url",
            "role",
            "category",
            "outgoing_count",
            "incoming_count",
            "total_count",
        ],
    )


def articles_not_reaching_paid(
    articles: pd.DataFrame,
    edges: pd.DataFrame,
    target_roles: set[str],
) -> pd.DataFrame:
    graph = build_graph(edges)
    roles = {row["id"]: row["role"] for _, row in articles.iterrows()}
    source_articles = articles[articles["role"].isin(target_roles)].copy()

    gap_ids = []
    for _, row in source_articles.iterrows():
        article_id = str(row.get("id", "")).strip()
        if article_id and not reaches_paid_or_product(article_id, graph, roles):
            gap_ids.append(article_id)

    return articles[articles["id"].isin(gap_ids)].copy()


def _node_lines(articles: pd.DataFrame, node_ids: dict[str, str]) -> list[str]:
    lines = []
    for index, row in articles.iterrows():
        raw_id = str(row.get("id", "")).strip() or f"ARTICLE_{index + 1}"
        node_id = node_ids.get(raw_id, safe_mermaid_id(raw_id))
        title = escape_node_label(row.get("title", "") or raw_id)
        role = escape_node_label(row.get("role", "") or "未分類")
        lines.append(f'  {node_id}["{title}\\n{role}"]')
    return lines


def _edge_line(edge, node_ids: dict[str, str]) -> str | None:
    source_id = str(edge.get("source_id", "")).strip()
    target_id = str(edge.get("target_id", "")).strip()
    source_node = node_ids.get(source_id)
    target_node = node_ids.get(target_id)
    if not source_node or not target_node:
        return None

    relation_type = escape_edge_label(edge.get("relation_type", ""))
    strength = str(edge.get("strength", "")).strip().lower()

    if strength == "weak":
        if relation_type:
            return f"  {source_node} -. {relation_type} .-> {target_node}"
        return f"  {source_node} -.-> {target_node}"

    if relation_type:
        return f"  {source_node} -->|{relation_type}| {target_node}"
    return f"  {source_node} --> {target_node}"


def _class_lines(articles: pd.DataFrame, node_ids: dict[str, str]) -> list[str]:
    lines = CLASS_DEFS.copy()
    for index, row in articles.iterrows():
        raw_id = str(row.get("id", "")).strip() or f"ARTICLE_{index + 1}"
        node_id = node_ids.get(raw_id)
        if not node_id:
            continue
        class_name = ROLE_CLASS_MAP.get(row.get("role", ""), "unknown")
        lines.append(f"  class {node_id} {class_name};")
    return lines


def build_mermaid(articles: pd.DataFrame, edges: pd.DataFrame) -> str:
    node_ids = get_node_id_map(articles)
    lines = ["```mermaid", "flowchart LR"]

    if articles.empty:
        lines.append('  EMPTY["記事がありません"]')
    else:
        lines.extend(_node_lines(articles, node_ids))
        for _, edge in edges.iterrows():
            edge_line = _edge_line(edge, node_ids)
            if edge_line:
                lines.append(edge_line)
        lines.extend(_class_lines(articles, node_ids))

    lines.append("```")
    return "\n".join(lines)


def _article_table_rows(articles: pd.DataFrame, columns: list[str]) -> list[list[str]]:
    rows = []
    for _, row in articles.iterrows():
        values = [article_link(row.get("title", ""), row.get("url", ""))]
        values.extend(row.get(column, "") for column in columns)
        rows.append(values)
    return rows


def _append_article_section(
    lines: list[str],
    articles: pd.DataFrame,
    headers: list[str],
    columns: list[str],
    empty_message: str = "該当記事はありません。",
) -> None:
    if articles.empty:
        lines.append(empty_message)
    else:
        lines.append(markdown_table(headers, _article_table_rows(articles, columns)))
    lines.append("")


def write_sitemap(articles: pd.DataFrame, edges: pd.DataFrame, valid_edge_df: pd.DataFrame) -> None:
    article_ids = set(articles["id"].fillna(""))
    invalid_rows = invalid_edge_rows(edges, article_ids)

    lines = ["# 記事サイトマップ", ""]
    if valid_edge_df.empty:
        lines.extend(
            [
                "まだ記事間の接続が設定されていません。",
                "",
                "data/edges.csv に source_id と target_id を入力すると、記事同士の導線図が生成されます。",
                "",
            ]
        )

    lines.extend([build_mermaid(articles, valid_edge_df), ""])

    if invalid_rows:
        lines.extend(
            [
                "## edges.csv の確認が必要な行",
                "",
                markdown_table(
                    ["source_id", "target_id", "relation_type", "strength", "memo"],
                    invalid_rows,
                ),
                "",
            ]
        )

    (OUTPUT_DIR / "sitemap.md").write_text("\n".join(lines), encoding="utf-8")


def write_theme_maps(articles: pd.DataFrame, valid_edge_df: pd.DataFrame) -> None:
    THEME_MAPS_DIR.mkdir(parents=True, exist_ok=True)

    if articles.empty:
        (THEME_MAPS_DIR / "未分類.md").write_text(
            "# 未分類 の記事ネットワーク図\n\nまだ記事がありません。\n",
            encoding="utf-8",
        )
        return

    categories = sorted(set(articles["category"].replace("", "未分類")))
    for category in categories:
        category_articles = articles[articles["category"].replace("", "未分類") == category]
        category_ids = set(category_articles["id"].fillna(""))
        category_edges = valid_edge_df[
            valid_edge_df["source_id"].isin(category_ids)
            | valid_edge_df["target_id"].isin(category_ids)
        ].copy()

        theme_ids = category_ids | set(category_edges["source_id"].fillna("")) | set(
            category_edges["target_id"].fillna("")
        )
        theme_articles = articles[articles["id"].isin(theme_ids)].copy()

        lines = [f"# {category} の記事ネットワーク図", ""]
        if category_edges.empty:
            lines.extend(
                [
                    "このカテゴリに関係する記事間の接続は、まだ設定されていません。",
                    "",
                ]
            )
        lines.extend([build_mermaid(theme_articles, category_edges), ""])

        filename = sanitize_filename(category)
        (THEME_MAPS_DIR / f"{filename}.md").write_text("\n".join(lines), encoding="utf-8")


def write_orphan_report(articles: pd.DataFrame, valid_edge_df: pd.DataFrame) -> None:
    orphan_articles = find_orphan_articles(articles, valid_edge_df)
    lines = ["# 孤立記事レポート", ""]

    _append_article_section(
        lines,
        orphan_articles,
        ["title", "role", "category", "priority", "cta_exists", "memo"],
        ["role", "category", "priority", "cta_exists", "memo"],
        "孤立記事はありません。",
    )

    (OUTPUT_DIR / "orphan_articles.md").write_text("\n".join(lines), encoding="utf-8")


def write_hub_report(articles: pd.DataFrame, valid_edge_df: pd.DataFrame) -> None:
    hubs = hub_candidates(articles, valid_edge_df)
    lines = ["# ハブ記事候補", ""]

    if hubs.empty:
        lines.append("ハブ記事候補はありません。")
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
                [
                    "title",
                    "role",
                    "category",
                    "outgoing_count",
                    "incoming_count",
                    "total_count",
                ],
                rows,
            )
        )
    lines.append("")

    (OUTPUT_DIR / "hub_articles.md").write_text("\n".join(lines), encoding="utf-8")


def write_gap_report(articles: pd.DataFrame, valid_edge_df: pd.DataFrame) -> None:
    no_next = articles[
        (articles["next_article_1"].fillna("") == "") & (articles["next_article_2"].fillna("") == "")
    ].copy()
    source_ids = set(valid_edge_df["source_id"].fillna(""))
    no_edge_out = articles[~articles["id"].isin(source_ids)].copy()
    cta_needs_review = articles[articles["cta_exists"].fillna("").isin(["", "要確認"])].copy()
    funnel_not_reaching = articles_not_reaching_paid(articles, valid_edge_df, FUNNEL_SOURCE_ROLES)
    entry_not_reaching = articles_not_reaching_paid(articles, valid_edge_df, {"入口記事"})

    lines = ["# 導線ギャップレポート", ""]

    lines.extend(["## 商品記事・有料導線記事へ到達しない入口記事", ""])
    _append_article_section(
        lines,
        entry_not_reaching,
        ["title", "category", "priority", "cta_exists", "memo"],
        ["category", "priority", "cta_exists", "memo"],
    )

    lines.extend(["## next_article_1 / next_article_2 が未入力の記事", ""])
    _append_article_section(
        lines,
        no_next,
        ["title", "role", "category", "priority", "cta_exists", "memo"],
        ["role", "category", "priority", "cta_exists", "memo"],
    )

    lines.extend(["## edges.csv 上で source_id として未登場の記事", ""])
    _append_article_section(
        lines,
        no_edge_out,
        ["title", "role", "category", "priority", "cta_exists", "memo"],
        ["role", "category", "priority", "cta_exists", "memo"],
    )

    lines.extend(["## CTAが要確認または空欄の記事", ""])
    _append_article_section(
        lines,
        cta_needs_review,
        ["title", "role", "category", "priority", "cta_exists", "memo"],
        ["role", "category", "priority", "cta_exists", "memo"],
    )

    lines.extend(["## 有料導線記事・商品記事へ到達しない入口・共感・教育記事", ""])
    _append_article_section(
        lines,
        funnel_not_reaching,
        ["title", "role", "category", "priority", "cta_exists", "memo"],
        ["role", "category", "priority", "cta_exists", "memo"],
    )

    (OUTPUT_DIR / "gap_report.md").write_text("\n".join(lines), encoding="utf-8")


def generate_sitemap_outputs() -> None:
    ensure_csvs()
    articles = read_articles()
    edges = read_edges()
    valid_edge_df = valid_edges(edges, set(articles["id"].fillna("")))

    write_sitemap(articles, edges, valid_edge_df)
    write_theme_maps(articles, valid_edge_df)
    write_orphan_report(articles, valid_edge_df)
    write_gap_report(articles, valid_edge_df)
    write_hub_report(articles, valid_edge_df)


def main() -> int:
    try:
        generate_sitemap_outputs()
    except Exception as exc:
        print(f"サイトマップ関連ファイルの生成に失敗しました: {exc}")
        return 1

    print("sitemap.md, theme_maps/, orphan_articles.md, gap_report.md, hub_articles.md を生成しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

