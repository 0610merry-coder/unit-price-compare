# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import random
import re
import sys
import time
import zipfile
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape as xml_escape


OUTPUT_COLUMNS = [
    "No.",
    "質問の要約（1行で）",
    "閲覧数",
    "回答数",
    "回答の質（○/△/×）",
    "ベストアンサー要約（未設定は代表回答）",
    "悩みのタイプ分類",
    "質問URL",
    "質問者⇒男性側or女性側",
]

DEFAULT_USER_AGENT = (
    "PermissionedResearchExcelTool/1.0 "
    "(robots-aware; contact_required_for_production_use)"
)


@dataclass
class QuestionRecord:
    url: str = ""
    question_id: str = ""
    title: str = ""
    question_text: str = ""
    category: str = ""
    view_count: str = ""
    answer_count: str = ""
    best_answer: str = ""
    answers: list[str] = field(default_factory=list)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Yahoo!知恵袋データを指定列のExcelに整形します。"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    official = subparsers.add_parser(
        "official", help="正式提供CSV/TSVからExcelを作成します。"
    )
    official.add_argument("--questions", required=True, help="質問データCSV/TSV")
    official.add_argument("--answers", help="回答データCSV/TSV（任意）")
    official.add_argument("--keyword", default="セックスレス")
    official.add_argument("--category", default="")
    official.add_argument("--limit", type=int, default=1500)
    official.add_argument("--output", required=True, help="出力 .xlsx または .csv")

    urls = subparsers.add_parser(
        "urls", help="許可済みURLリストから取得してExcelを作成します。"
    )
    urls.add_argument("--urls", required=True, help="1行1URLのテキストファイル")
    urls.add_argument("--i-have-permission", action="store_true")
    urls.add_argument("--keyword", default="セックスレス")
    urls.add_argument("--category", default="")
    urls.add_argument("--limit", type=int, default=1500)
    urls.add_argument("--delay-min", type=float, default=10.0)
    urls.add_argument("--delay-max", type=float, default=30.0)
    urls.add_argument("--cache-dir", default=".cache")
    urls.add_argument("--user-agent", default=DEFAULT_USER_AGENT)
    urls.add_argument("--output", required=True, help="出力 .xlsx または .csv")

    extract_urls = subparsers.add_parser(
        "extract-urls",
        help="ローカルのHTML/TXT/CSVから知恵袋の質問URLだけを抜き出します。",
    )
    extract_urls.add_argument("--input", required=True, help="入力ファイル")
    extract_urls.add_argument("--output", required=True, help="出力 urls.txt")
    extract_urls.add_argument("--limit", type=int, default=2000)

    args = parser.parse_args()

    if args.command == "official":
        records = load_official_records(
            questions_path=Path(args.questions),
            answers_path=Path(args.answers) if args.answers else None,
        )
    elif args.command == "urls":
        if not args.i_have_permission:
            print(
                "URL取得モードは、対象サイト・URLの利用許可がある場合だけ使ってください。"
                "実行するには --i-have-permission を付けてください。",
                file=sys.stderr,
            )
            return 2
        records = load_url_records(
            urls_path=Path(args.urls),
            cache_dir=Path(args.cache_dir),
            user_agent=args.user_agent,
            delay_min=args.delay_min,
            delay_max=args.delay_max,
            limit=args.limit,
        )
    elif args.command == "extract-urls":
        input_path = Path(args.input)
        output_path = Path(args.output)
        source_text = read_text_auto(input_path)
        urls = extract_question_urls(source_text, limit=args.limit)
        write_urls_file(urls, output_path)
        print(f"URL抽出完了: {len(urls)}件 -> {args.output}")
        return 0
    else:
        parser.error("unknown command")

    filtered = filter_records(records, keyword=args.keyword, category=args.category)
    rows = build_output_rows(filtered[: args.limit])
    write_table(rows, Path(args.output))
    print(f"完了: {len(rows)}件 -> {args.output}")
    return 0


def load_official_records(
    questions_path: Path,
    answers_path: Path | None = None,
) -> list[QuestionRecord]:
    question_rows = read_table(questions_path)
    answer_rows = read_table(answers_path) if answers_path else []

    answers_by_qid = group_answers(answer_rows)
    records: list[QuestionRecord] = []

    for row in question_rows:
        qid = pick_value(row, ["question_id", "qid", "質問ID", "質問id", "id"])
        title = pick_value(
            row,
            [
                "question_title",
                "title",
                "タイトル",
                "質問タイトル",
                "質問のタイトル",
            ],
        )
        question_text = pick_value(
            row,
            [
                "question_body",
                "body",
                "text",
                "content",
                "本文",
                "質問本文",
                "質問内容",
            ],
        )
        category = pick_value(row, ["category", "カテゴリ", "カテゴリ名"])
        url = pick_value(row, ["url", "question_url", "質問URL", "質問url"])
        view_count = pick_value(row, ["view_count", "views", "閲覧数"])
        answer_count = pick_value(row, ["answer_count", "answers_count", "回答数"])
        best_answer = pick_value(
            row,
            [
                "best_answer",
                "best_answer_body",
                "accepted_answer",
                "ベストアンサー",
                "ベストアンサー本文",
            ],
        )

        answers = answers_by_qid.get(qid, [])
        if not best_answer:
            best_answer = pick_best_answer(answers)
        if not answer_count and answers:
            answer_count = str(len(answers))

        records.append(
            QuestionRecord(
                url=url,
                question_id=qid,
                title=title,
                question_text=question_text,
                category=category,
                view_count=normalize_number(view_count),
                answer_count=normalize_number(answer_count),
                best_answer=best_answer,
                answers=answers,
            )
        )

    return records


def read_table(path: Path | None) -> list[dict[str, str]]:
    if path is None:
        return []
    if not path.exists():
        raise FileNotFoundError(path)

    text = read_text_auto(path)
    sample = text[:4096]
    delimiter = "\t" if sample.count("\t") >= sample.count(",") else ","

    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
    return [{normalize_header(k): (v or "").strip() for k, v in row.items()} for row in reader]


def read_text_auto(path: Path) -> str:
    raw = path.read_bytes()[:4]
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return path.read_text(encoding="utf-16")
    if raw.startswith(b"\xef\xbb\xbf"):
        return path.read_text(encoding="utf-8-sig")

    for encoding in ("utf-8-sig", "cp932", "utf-16"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue

    return path.read_text(encoding="utf-8-sig", errors="replace")


def extract_question_urls(text: str, limit: int = 2000) -> list[str]:
    text = html.unescape(text)
    patterns = [
        re.compile(
            r"https?://detail\.chiebukuro\.yahoo\.co\.jp/qa/question_detail/q\d+",
            re.IGNORECASE,
        ),
        re.compile(
            r"/qa/question_detail/q\d+",
            re.IGNORECASE,
        ),
        re.compile(
            r"question_detail/q\d+",
            re.IGNORECASE,
        ),
    ]

    seen: set[str] = set()
    urls: list[str] = []
    for pattern in patterns:
        for match in pattern.finditer(text):
            raw = match.group(0)
            normalized = normalize_question_url(raw)
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            urls.append(normalized)
            if len(urls) >= limit:
                return urls
    return urls


def normalize_question_url(value: str) -> str:
    value = value.strip().strip("\"'()[]<>")
    match = re.search(r"q\d+", value, flags=re.IGNORECASE)
    if not match:
        return ""
    return (
        "https://detail.chiebukuro.yahoo.co.jp/qa/question_detail/"
        f"{match.group(0).lower()}"
    )


def write_urls_file(urls: list[str], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    content = "\n".join(urls)
    if content:
        content += "\n"
    output_path.write_text(content, encoding="utf-8-sig")


def normalize_header(value: str | None) -> str:
    return (value or "").strip()


def pick_value(row: dict[str, str], candidates: list[str]) -> str:
    lower_map = {key.lower(): value for key, value in row.items()}
    for candidate in candidates:
        if candidate in row and row[candidate]:
            return row[candidate].strip()
        lowered = candidate.lower()
        if lowered in lower_map and lower_map[lowered]:
            return lower_map[lowered].strip()
    return ""


def group_answers(answer_rows: list[dict[str, str]]) -> dict[str, list[str]]:
    grouped: dict[str, list[tuple[bool, str]]] = {}
    for row in answer_rows:
        qid = pick_value(row, ["question_id", "qid", "質問ID", "質問id"])
        body = pick_value(
            row,
            ["answer_body", "body", "text", "content", "回答本文", "回答内容"],
        )
        if not qid or not body:
            continue
        best_flag = pick_value(
            row,
            [
                "best_answer_flag",
                "is_best_answer",
                "accepted",
                "ベストアンサーフラグ",
            ],
        )
        is_best = best_flag.strip().lower() in {"1", "true", "yes", "y", "best", "ba"}
        grouped.setdefault(qid, []).append((is_best, body))

    result: dict[str, list[str]] = {}
    for qid, items in grouped.items():
        items.sort(key=lambda item: (not item[0], -len(item[1])))
        result[qid] = [body for _, body in items]
    return result


def load_url_records(
    urls_path: Path,
    cache_dir: Path,
    user_agent: str,
    delay_min: float,
    delay_max: float,
    limit: int,
) -> list[QuestionRecord]:
    urls = [
        line.strip()
        for line in read_text_auto(urls_path).splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    cache_dir.mkdir(parents=True, exist_ok=True)

    robots_cache: dict[str, RobotFileParser] = {}
    records: list[QuestionRecord] = []

    for url in urls:
        if len(records) >= limit:
            break

        if not is_url_allowed(url, user_agent, robots_cache):
            print(f"SKIP robots.txt: {url}", file=sys.stderr)
            continue

        html_source = fetch_with_cache(url, cache_dir, user_agent)
        if not html_source:
            continue

        records.append(parse_question_page(html_source, url))

        delay = random.uniform(delay_min, delay_max)
        time.sleep(delay)

    return records


def is_url_allowed(
    url: str,
    user_agent: str,
    robots_cache: dict[str, RobotFileParser],
) -> bool:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return False

    base = f"{parsed.scheme}://{parsed.netloc}"
    if base not in robots_cache:
        parser = RobotFileParser()
        parser.set_url(f"{base}/robots.txt")
        try:
            parser.read()
        except Exception as exc:  # noqa: BLE001
            print(f"WARN robots.txtを読めませんでした: {base} ({exc})", file=sys.stderr)
            return False
        robots_cache[base] = parser

    return robots_cache[base].can_fetch(user_agent, url)


def fetch_with_cache(url: str, cache_dir: Path, user_agent: str) -> str:
    cache_key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    cache_path = cache_dir / f"{cache_key}.html"
    if cache_path.exists():
        return cache_path.read_text(encoding="utf-8", errors="replace")

    try:
        request = Request(url, headers={"User-Agent": user_agent})
        with urlopen(request, timeout=30) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            html_source = response.read().decode(charset, errors="replace")
    except Exception as exc:  # noqa: BLE001
        print(f"WARN 取得失敗: {url} ({exc})", file=sys.stderr)
        return ""

    cache_path.write_text(html_source, encoding="utf-8")
    return html_source


def parse_question_page(html_source: str, url: str) -> QuestionRecord:
    json_ld_items = extract_json_ld(html_source)
    q_entity = find_question_entity(json_ld_items)

    title = ""
    question_text = ""
    best_answer = ""
    answers: list[str] = []
    answer_count = ""

    if q_entity:
        title = str(q_entity.get("name") or "").strip()
        question_text = html_to_text(str(q_entity.get("text") or ""))
        answer_count = normalize_number(str(q_entity.get("answerCount") or ""))

        accepted = q_entity.get("acceptedAnswer")
        if isinstance(accepted, list):
            accepted = accepted[0] if accepted else None
        if isinstance(accepted, dict):
            best_answer = html_to_text(str(accepted.get("text") or ""))
            if best_answer:
                answers.append(best_answer)

        suggested = q_entity.get("suggestedAnswer")
        if isinstance(suggested, dict):
            suggested = [suggested]
        if isinstance(suggested, list):
            for item in suggested:
                if isinstance(item, dict):
                    text = html_to_text(str(item.get("text") or ""))
                    if text and text not in answers:
                        answers.append(text)

    if not title:
        title = first_nonempty(
            meta_content(html_source, "og:title"),
            meta_content(html_source, "twitter:title"),
            text_of_tag(html_source, "h1"),
            text_of_tag(html_source, "title"),
        )
    if not question_text:
        question_text = first_nonempty(
            meta_content(html_source, "description"),
            text_of_tag(html_source, "article"),
            text_of_tag(html_source, "main"),
        )

    page_text = strip_tags(html_source)
    view_count = find_count(page_text, r"([0-9０-９,，]+)\s*閲覧")
    if not answer_count:
        answer_count = find_count(page_text, r"([0-9０-９,，]+)\s*回答")
    if not answer_count and answers:
        answer_count = str(len(answers))
    if not best_answer:
        best_answer = pick_best_answer(answers)

    category = infer_category(page_text)

    return QuestionRecord(
        url=url,
        title=clean_text(title),
        question_text=clean_text(question_text),
        category=category,
        view_count=view_count,
        answer_count=answer_count,
        best_answer=clean_text(best_answer),
        answers=[clean_text(answer) for answer in answers if clean_text(answer)],
    )


def extract_json_ld(html_source: str) -> list[Any]:
    items: list[Any] = []
    pattern = re.compile(
        r"<script\b(?=[^>]*type=[\"']application/ld\+json[\"'])[^>]*>(.*?)</script>",
        re.IGNORECASE | re.DOTALL,
    )
    for match in pattern.finditer(html_source):
        raw = html.unescape(match.group(1)).strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, list):
            items.extend(parsed)
        else:
            items.append(parsed)
    return items


def find_question_entity(items: list[Any]) -> dict[str, Any]:
    queue = list(items)
    while queue:
        item = queue.pop(0)
        if isinstance(item, dict):
            item_type = item.get("@type")
            if item_type == "Question" or (
                isinstance(item_type, list) and "Question" in item_type
            ):
                return item
            for key in ("mainEntity", "@graph", "itemListElement"):
                value = item.get(key)
                if isinstance(value, list):
                    queue.extend(value)
                elif isinstance(value, dict):
                    queue.append(value)
        elif isinstance(item, list):
            queue.extend(item)
    return {}


def meta_content(html_source: str, name: str) -> str:
    tag_pattern = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
    attr_pattern = re.compile(
        r"([:\w-]+)\s*=\s*([\"'])(.*?)\2",
        re.IGNORECASE | re.DOTALL,
    )
    for tag_match in tag_pattern.finditer(html_source):
        attrs = {
            key.lower(): html.unescape(value).strip()
            for key, _, value in attr_pattern.findall(tag_match.group(0))
        }
        if attrs.get("property") == name or attrs.get("name") == name:
            return attrs.get("content", "").strip()
    return ""


def text_of_tag(html_source: str, tag_name: str) -> str:
    pattern = re.compile(
        rf"<{re.escape(tag_name)}\b[^>]*>(.*?)</{re.escape(tag_name)}>",
        re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(html_source)
    if not match:
        return ""
    return strip_tags(match.group(1))


def first_nonempty(*values: str) -> str:
    for value in values:
        if value and value.strip():
            return value.strip()
    return ""


def html_to_text(value: str) -> str:
    return strip_tags(value)


def strip_tags(value: str) -> str:
    value = re.sub(r"(?is)<script\b.*?</script>", " ", value)
    value = re.sub(r"(?is)<style\b.*?</style>", " ", value)
    value = re.sub(r"(?s)<[^>]+>", " ", value)
    return clean_text(html.unescape(value))


def find_count(text: str, pattern: str) -> str:
    match = re.search(pattern, text)
    if not match:
        return ""
    return normalize_number(match.group(1))


def infer_category(page_text: str) -> str:
    if "生き方と恋愛、人間関係の悩み" in page_text:
        return "生き方と恋愛、人間関係の悩み"
    return ""


def filter_records(
    records: list[QuestionRecord],
    keyword: str,
    category: str,
) -> list[QuestionRecord]:
    result: list[QuestionRecord] = []
    keyword = keyword.strip()
    category = category.strip()

    for record in records:
        haystack = "\n".join(
            [
                record.title,
                record.question_text,
                record.best_answer,
                "\n".join(record.answers[:3]),
            ]
        )
        if keyword and keyword not in haystack:
            continue
        if category and record.category and category not in record.category:
            continue
        result.append(record)

    return result


def build_output_rows(records: list[QuestionRecord]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for index, record in enumerate(records, start=1):
        question_full = join_parts(record.title, record.question_text)
        representative_answer = record.best_answer or pick_best_answer(record.answers)
        rows.append(
            {
                "No.": str(index),
                "質問の要約（1行で）": summarize(question_full, max_len=80),
                "閲覧数": record.view_count,
                "回答数": record.answer_count or str(len(record.answers) or ""),
                "回答の質（○/△/×）": judge_answer_quality(representative_answer),
                "ベストアンサー要約（未設定は代表回答）": summarize(
                    representative_answer, max_len=110
                ),
                "悩みのタイプ分類": classify_problem_type(question_full),
                "質問URL": record.url,
                "質問者⇒男性側or女性側": classify_questioner_side(question_full),
            }
        )
    return rows


def join_parts(*parts: str) -> str:
    return clean_text(" ".join(part for part in parts if part))


def clean_text(value: str) -> str:
    value = value.replace("\u3000", " ")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def normalize_number(value: str) -> str:
    value = value.translate(str.maketrans("０１２３４５６７８９，", "0123456789,"))
    value = re.sub(r"[^0-9]", "", value)
    return value


def summarize(text: str, max_len: int) -> str:
    text = clean_text(text)
    if not text:
        return ""
    sentence = re.split(r"(?<=[。！？!?])", text, maxsplit=1)[0].strip()
    if len(sentence) < 18 and len(text) > len(sentence):
        sentence = text
    if len(sentence) <= max_len:
        return sentence
    return sentence[: max_len - 1].rstrip() + "…"


def pick_best_answer(answers: list[str]) -> str:
    clean_answers = [clean_text(answer) for answer in answers if clean_text(answer)]
    if not clean_answers:
        return ""
    return max(clean_answers, key=len)


def judge_answer_quality(answer: str) -> str:
    answer = clean_text(answer)
    if not answer:
        return "×"
    weak_patterns = [
        "知らん",
        "わからない",
        "自分で考え",
        "釣り",
        "草",
        "w",
    ]
    if len(answer) < 25:
        return "×"
    if any(pattern in answer for pattern in weak_patterns) and len(answer) < 80:
        return "×"
    if len(answer) >= 120 and has_practical_language(answer):
        return "○"
    return "△"


def has_practical_language(text: str) -> bool:
    patterns = [
        "話し合",
        "相談",
        "伝え",
        "病院",
        "カウンセ",
        "離婚",
        "改善",
        "原因",
        "相手",
        "夫婦",
        "気持ち",
    ]
    return any(pattern in text for pattern in patterns)


def classify_problem_type(text: str) -> str:
    text = clean_text(text)
    rules = [
        ("妊活・子ども", ["妊活", "子供が欲しい", "子どもが欲しい", "赤ちゃん"]),
        ("産後・育児", ["産後", "出産後", "育児", "授乳"]),
        ("離婚・別居検討", ["離婚", "別居", "慰謝料"]),
        ("浮気・不倫不安", ["浮気", "不倫", "風俗", "他の女性", "他の男性"]),
        ("年齢・体力・健康", ["ED", "勃起", "更年期", "病気", "体調", "性欲がない"]),
        ("交際中のレス", ["彼氏", "彼女", "恋人", "婚約", "同棲"]),
        ("レスを拒否する側", ["したくない", "触られたくない", "拒否して", "気持ち悪い"]),
        ("レスに悩む側", ["拒否され", "断られ", "してくれない", "相手にされない"]),
        ("夫婦関係悪化", ["夫婦", "妻", "夫", "旦那", "嫁", "会話", "愛情"]),
    ]
    for label, keywords in rules:
        if any(keyword in text for keyword in keywords):
            return label
    return "その他"


def classify_questioner_side(text: str) -> str:
    text = clean_text(text)
    male_patterns = [
        r"私は夫",
        r"自分は夫",
        r"僕",
        r"俺",
        r"男性です",
        r"男です",
        r"旦那側",
        r"夫側",
    ]
    female_patterns = [
        r"私は妻",
        r"自分は妻",
        r"女性です",
        r"女です",
        r"妻側",
        r"嫁です",
        r"主婦",
    ]
    if any(re.search(pattern, text) for pattern in male_patterns):
        return "男性側"
    if any(re.search(pattern, text) for pattern in female_patterns):
        return "女性側"
    return "不明"


def write_table(rows: list[dict[str, str]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    suffix = output_path.suffix.lower()
    if suffix == ".csv":
        write_csv(rows, output_path)
    elif suffix == ".xlsx":
        write_xlsx(rows, output_path)
    else:
        raise ValueError("出力拡張子は .xlsx または .csv にしてください。")


def write_csv(rows: list[dict[str, str]], output_path: Path) -> None:
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def write_xlsx(rows: list[dict[str, str]], output_path: Path) -> None:
    sheet_rows = [OUTPUT_COLUMNS]
    sheet_rows.extend([[row.get(column, "") for column in OUTPUT_COLUMNS] for row in rows])

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", xlsx_content_types())
        archive.writestr("_rels/.rels", xlsx_root_rels())
        archive.writestr("docProps/app.xml", xlsx_app_properties())
        archive.writestr("docProps/core.xml", xlsx_core_properties())
        archive.writestr("xl/workbook.xml", xlsx_workbook())
        archive.writestr("xl/_rels/workbook.xml.rels", xlsx_workbook_rels())
        archive.writestr("xl/styles.xml", xlsx_styles())
        archive.writestr("xl/worksheets/sheet1.xml", xlsx_sheet(sheet_rows))


def xlsx_content_types() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>"""


def xlsx_root_rels() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>"""


def xlsx_app_properties() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Python</Application>
</Properties>"""


def xlsx_core_properties() -> str:
    now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:creator>chiebukuro_excel_tool</dc:creator>
  <cp:lastModifiedBy>chiebukuro_excel_tool</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>"""


def xlsx_workbook() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="知恵袋抽出" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""


def xlsx_workbook_rels() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""


def xlsx_styles() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="11"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><name val="Calibri"/></font>
  </fonts>
  <fills count="3">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFD9EAF7"/><bgColor indexed="64"/></patternFill></fill>
  </fills>
  <borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="2">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
  </cellXfs>
  <cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""


def xlsx_sheet(sheet_rows: list[list[str]]) -> str:
    max_row = len(sheet_rows)
    max_col = len(OUTPUT_COLUMNS)
    dimension = f"A1:{column_letter(max_col)}{max_row}"
    widths = [8, 45, 12, 10, 16, 55, 22, 48, 22]
    cols = "".join(
        f'<col min="{idx}" max="{idx}" width="{width}" customWidth="1"/>'
        for idx, width in enumerate(widths, start=1)
    )
    rows_xml = []
    for row_idx, values in enumerate(sheet_rows, start=1):
        cells = []
        for col_idx, value in enumerate(values, start=1):
            ref = f"{column_letter(col_idx)}{row_idx}"
            style = ' s="1"' if row_idx == 1 else ""
            text = xml_escape(xml_safe_text(str(value)), {'"': "&quot;"})
            cells.append(f'<c r="{ref}" t="inlineStr"{style}><is><t>{text}</t></is></c>')
        rows_xml.append(f'<row r="{row_idx}">{"".join(cells)}</row>')

    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <dimension ref="{dimension}"/>
  <sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>
  <sheetFormatPr defaultRowHeight="15"/>
  <cols>{cols}</cols>
  <sheetData>{"".join(rows_xml)}</sheetData>
  <autoFilter ref="{dimension}"/>
</worksheet>"""


def column_letter(index: int) -> str:
    result = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        result = chr(65 + remainder) + result
    return result


def xml_safe_text(value: str) -> str:
    return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", value)


if __name__ == "__main__":
    raise SystemExit(main())
