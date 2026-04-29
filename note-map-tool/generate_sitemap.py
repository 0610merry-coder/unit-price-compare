from __future__ import annotations

import re
from collections import defaultdict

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


def _safe_mermaid_id(value: str) -> str:
    text = re.sub(r"[^0-9A-Za-z_]", "_", str(value or ""))
    text = re.sub(r"_+", "_", text).strip("_")
    if not text:
        text = "ARTICLE"
    if text[0].isdigit():
        text = f"A_{text}"
    return text


def _escape_node_label(value: str) -> str:
    text = str(value or "")
    text = text.replace("\\", "\\\\")
    text = text.replace('"', "#quot;")
    text = text.replace("[", "［").replace("]", "］")
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")
    return text


def _escape_edge_label(value: str) -> str:
    text = str(value or "関連記事")
    text = re.sub(r"[\r\n]+", " ", text)
    text = text.replace("|", "／").replace("<", "＜").replace(">", "＞")
    return text.strip() or "関連記事"


def _node_id_map(articles: pd.DataFrame) -> dict[str, str]:
    return {row["id"]: _safe_mermaid_id(row["id"]) for _, row in articles.iterrows() if row["id"]}


def _node_lines(articles: pd.DataFrame, node_ids: dict[str, str]) -> list[str]:
    lines = []
    used_node_ids: set[str] = set()
    for index, row in articles.iterrows():
        raw_id = row.get("id", "")
        node_id = node_ids.get(raw_id) or _safe_mermaid_id(f"ARTICLE_{index}")
        while node_id in used_node_ids:
            node_id = f"{node_id}_{index}"
        used_node_ids.add(node_id)

        title = _escape_node_label(row.get("title", "") or raw_id or f"記事{index + 1}")
        role = _escape_node_label(row.get("role", "") or "未分類")
        lines.append(f'  {node_id}["{title}\\n{role}"]')
    return lines


def _edge_line(edge, node_ids: dict[str, str]) -> str | None:
    source_id = str(edge.get("source_id", "")).strip()
    target_id = str(edge.get("target_id", "")).strip()
    source_node = node_ids.get(source_id)
    target_node = node_ids.get(target_id)
    if not source_node or not target_node:
        return None

    relation_type = _escape_edge_label(edge.get("relation_type", "関連記事"))
    strength = str(edge.get("strength", "")).strip().lower()

    if strength == "strong":
        return f"  {source_node} == {relation_type} ==> {target_node}"
    if strength == "weak":
        return f"  {source_node} -. {relation_type} .-> {target_node}"
    return f"  {source_node} -->|{relation_type}| {target_node}"


def _class_lines(articles: pd.DataFrame, node_ids: dict[str, str]) -> list[str]:
    lines = CLASS_DEFS.copy()
    for _, row in articles.iterrows():
        node_id = node_ids.get(row.get("id", ""))
        if not node_id:
            continue
        class_name = ROLE_CLASS_MAP.get(row.get("role", ""), "unknown")
        lines.append(f"  class {node_id} {class_name};")
    return lines


def _valid_edges(edges: pd.DataFrame, article_ids: set[str]) -> pd.DataFrame:
    if edges.empty:
        return edges
    not_blank = (edges["source_id"].fillna("") != "") & (edges["target_id"].fillna("") != "")
    known_articles = edges["source_id"].isin(article_ids) & edges["target_id"].isin(article_ids)
    return edges[not_blank & known_articles]


def build_mermaid(articles: pd.DataFrame, edges: pd.DataFrame) -> str:
    node_ids = _node_id_map(articles)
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


def _invalid_edge_rows(edges: pd.DataFrame, article_ids: set[str]) -> list[list[str]]:
    rows = []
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
                    "source_idまたはtarget_idがarticles.csvに存在しません",
                ]
            )
    return rows


def write_sitemap(articles: pd.DataFrame, edges: pd.DataFrame, valid_edges: pd.DataFrame) -> None:
    article_ids = set(articles["id"].fillna(""))
    invalid_rows = _invalid_edge_rows(edges, article_ids)

    lines = ["# 記事ネットワーク図", ""]
    if valid_edges.empty:
        lines.extend(["まだ記事間の接続が設定されていません。", ""])
    lines.extend([build_mermaid(articles, valid_edges), ""])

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


def write_theme_maps(articles: pd.DataFrame, valid_edges: pd.DataFrame) -> None:
    if articles.empty:
        (THEME_MAPS_DIR / "未分類.md").write_text(
            "# 未分類\n\nまだ記事がありません。\n", encoding="utf-8"
        )
        return

    for category in sorted(set(articles["category"].replace("", "未分類"))):
        category_articles = articles[articles["category"].replace("", "未分類") == category]
        category_ids = set(category_articles["id"].fillna(""))
        category_edges = valid_edges[
            valid_edges["source_id"].isin(category_ids) & valid_edges["target_id"].isin(category_ids)
        ]

        lines = [f"# {category} の記事ネットワーク図", ""]
        if category_edges.empty:
            lines.extend(["このカテゴリ内では、まだ記事間の接続が設定されていません。", ""])
        lines.extend([build_mermaid(category_articles, category_edges), ""])

        filename = sanitize_filename(category)
        (THEME_MAPS_DIR / f"{filename}.md").write_text("\n".join(lines), encoding="utf-8")


def write_orphan_report(articles: pd.DataFrame, valid_edges: pd.DataFrame) -> None:
    connected_ids = set(valid_edges["source_id"].fillna("")) | set(valid_edges["target_id"].fillna(""))
    orphan_articles = articles[~articles["id"].isin(connected_ids)]

    lines = ["# 孤立記事レポート", ""]
    if orphan_articles.empty:
        lines.append("孤立記事はありません。")
    else:
        rows = []
        for _, row in orphan_articles.iterrows():
            rows.append(
                [
                    article_link(row.get("title", ""), row.get("url", "")),
                    row.get("role", ""),
                    row.get("category", ""),
                    row.get("priority", ""),
                ]
            )
        lines.append(markdown_table(["title", "role", "category", "priority"], rows))
    lines.append("")

    (OUTPUT_DIR / "orphan_articles.md").write_text("\n".join(lines), encoding="utf-8")


def _build_graph(valid_edges: pd.DataFrame) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = defaultdict(set)
    for _, edge in valid_edges.iterrows():
        source_id = str(edge.get("source_id", "")).strip()
        target_id = str(edge.get("target_id", "")).strip()
        if source_id and target_id:
            graph[source_id].add(target_id)
    return graph


def _reaches_paid_or_product(start_id: str, graph: dict[str, set[str]], roles: dict[str, str]) -> bool:
    stack = list(graph.get(start_id, set()))
    visited: set[str] = set()

    while stack:
        article_id = stack.pop()
        if article_id in visited:
            continue
        visited.add(article_id)

        if roles.get(article_id) in {"有料導線記事", "商品記事"}:
            return True

        stack.extend(graph.get(article_id, set()) - visited)

    return False


def write_gap_report(articles: pd.DataFrame, valid_edges: pd.DataFrame) -> None:
    roles = {row["id"]: row["role"] for _, row in articles.iterrows()}
    graph = _build_graph(valid_edges)
    entry_articles = articles[articles["role"] == "入口記事"]

    gap_rows = []
    for _, row in entry_articles.iterrows():
        article_id = row.get("id", "")
        if not _reaches_paid_or_product(article_id, graph, roles):
            gap_rows.append(
                [
                    article_link(row.get("title", ""), row.get("url", "")),
                    row.get("category", ""),
                    row.get("priority", ""),
                    row.get("memo", ""),
                ]
            )

    lines = ["# 導線ギャップレポート", ""]
    if entry_articles.empty:
        lines.append("入口記事がまだありません。")
    elif not gap_rows:
        lines.append("すべての入口記事が、有料導線記事または商品記事へ到達できます。")
    else:
        lines.append(
            markdown_table(["title", "category", "priority", "memo"], gap_rows)
        )
    lines.append("")

    (OUTPUT_DIR / "gap_report.md").write_text("\n".join(lines), encoding="utf-8")


def generate_sitemap_outputs() -> None:
    ensure_csvs()
    articles = read_articles()
    edges = read_edges()
    valid_edges = _valid_edges(edges, set(articles["id"].fillna("")))

    write_sitemap(articles, edges, valid_edges)
    write_theme_maps(articles, valid_edges)
    write_orphan_report(articles, valid_edges)
    write_gap_report(articles, valid_edges)


def main() -> int:
    try:
        generate_sitemap_outputs()
    except Exception as exc:
        print(f"サイトマップ関連ファイルの生成に失敗しました: {exc}")
        return 1

    print("output/sitemap.md, orphan_articles.md, gap_report.md, theme_maps/ を生成しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

