# -*- coding: utf-8 -*-
"""
Collect public note.com article URLs from hashtag pages and hashtag RSS feeds.

This tool intentionally avoids note.com's /search and /api paths. As of this
writing, note.com's robots.txt disallows those paths for generic crawlers.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterable
from urllib.parse import quote, urljoin, urlparse
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://note.com"
DEFAULT_TAGS = ["セックスレス"]
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "note-url-collector/1.0"
)

DATE_LABEL_RE = re.compile(
    r"^(今日|昨日|\d+秒前|\d+分前|\d+時間前|\d+日前|\d+週間前|\d+か月前|\d+ヶ月前|\d+年前|"
    r"\d{4}年\d{1,2}月\d{1,2}日)$"
)
ARTICLE_PATH_RE = re.compile(r"^/[^/?#]+/n/n[0-9a-f]+$")
YEN_RE = re.compile(r"^¥\s*([\d,]+)$")

OUTPUT_FIELDNAMES = [
    "no",
    "title",
    "url",
    "author",
    "author_url",
    "published_at",
    "published_label",
    "like_count",
    "price_yen",
    "is_paid",
    "tags",
    "sources",
    "thumbnail_url",
    "excerpt",
    "collected_at",
    "first_seen",
    "last_seen",
]
UPDATE_FROM_LATEST_FIELDS = [
    "title",
    "author",
    "author_url",
    "published_at",
    "published_label",
    "like_count",
    "price_yen",
    "is_paid",
    "thumbnail_url",
    "excerpt",
]


@dataclass
class NoteRecord:
    url: str
    title: str = ""
    tags: set[str] = field(default_factory=set)
    sources: set[str] = field(default_factory=set)
    author: str = ""
    author_url: str = ""
    published_at: str = ""
    published_label: str = ""
    like_count: str = ""
    price_yen: str = ""
    is_paid: str = ""
    thumbnail_url: str = ""
    excerpt: str = ""

    def merge(self, other: "NoteRecord") -> None:
        self.tags.update(other.tags)
        self.sources.update(other.sources)
        for attr in (
            "title",
            "author",
            "author_url",
            "published_at",
            "published_label",
            "like_count",
            "price_yen",
            "is_paid",
            "thumbnail_url",
            "excerpt",
        ):
            current = getattr(self, attr)
            incoming = getattr(other, attr)
            if not current and incoming:
                setattr(self, attr, incoming)

    def to_row(self, no: int, collected_at: str) -> dict[str, str]:
        return {
            "no": str(no),
            "title": self.title,
            "url": self.url,
            "author": self.author,
            "author_url": self.author_url,
            "published_at": self.published_at,
            "published_label": self.published_label,
            "like_count": self.like_count,
            "price_yen": self.price_yen,
            "is_paid": self.is_paid,
            "tags": ";".join(sorted(self.tags)),
            "sources": ";".join(sorted(self.sources)),
            "thumbnail_url": self.thumbnail_url,
            "excerpt": self.excerpt,
            "collected_at": collected_at,
            "first_seen": collected_at,
            "last_seen": collected_at,
        }


def build_hashtag_url(tag: str) -> str:
    return f"{BASE_URL}/hashtag/{quote(tag, safe='')}"


def build_rss_url(tag: str) -> str:
    return f"{build_hashtag_url(tag)}/rss"


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    return " ".join(value.replace("\u3000", " ").split())


def unique_keep_order(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        value = clean_text(value)
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return result


def normalize_article_url(href: str) -> str:
    absolute = urljoin(BASE_URL, href)
    parsed = urlparse(absolute)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


def is_note_article_href(href: str | None) -> bool:
    if not href:
        return False
    parsed = urlparse(href)
    path = parsed.path if parsed.netloc else href.split("?", 1)[0].split("#", 1)[0]
    return ARTICLE_PATH_RE.match(path) is not None


def first_attr(element, *names: str) -> str:
    for name in names:
        value = element.get(name)
        if value:
            return value
    return ""


def request_text(session: requests.Session, url: str, timeout: int) -> str:
    response = session.get(url, timeout=timeout)
    response.raise_for_status()
    if not response.encoding:
        response.encoding = response.apparent_encoding or "utf-8"
    return response.text


def parse_hashtag_html(html: str, tag: str) -> list[NoteRecord]:
    soup = BeautifulSoup(html, "html.parser")
    records: list[NoteRecord] = []
    seen_urls: set[str] = set()

    for section in soup.select("section.m-largeNoteWrapper"):
        link = section.select_one("a.m-largeNoteWrapper__link[href]")
        if not link or not is_note_article_href(link.get("href")):
            continue

        url = normalize_article_url(link["href"])
        if url in seen_urls:
            continue
        seen_urls.add(url)

        title = clean_text(first_attr(link, "title", "aria-label") or link.get_text(" ", strip=True))
        user_link = section.select_one("a.o-largeNoteSummary__user[href]")
        author = clean_text(user_link.get_text(" ", strip=True)) if user_link else ""
        author_url = normalize_profile_url(user_link.get("href")) if user_link else ""
        thumbnail = ""
        image = section.select_one("img.m-thumbnail__image")
        if image:
            thumbnail = first_attr(image, "data-src", "src")

        parts = [clean_text(part) for part in section.stripped_strings]
        parts = [part for part in parts if part]
        price_yen = ""
        is_paid = "false"
        published_label = ""
        like_count = ""

        for part in parts:
            price_match = YEN_RE.match(part)
            if price_match:
                price_yen = price_match.group(1).replace(",", "")
                is_paid = "true"
            if not published_label and DATE_LABEL_RE.match(part):
                published_label = part

        numeric_parts = [part for part in parts if part.isdigit()]
        if numeric_parts:
            like_count = numeric_parts[-1]

        records.append(
            NoteRecord(
                url=url,
                title=title,
                tags={tag},
                sources={"hashtag_popular"},
                author=author,
                author_url=author_url,
                published_label=published_label,
                like_count=like_count,
                price_yen=price_yen,
                is_paid=is_paid,
                thumbnail_url=thumbnail,
            )
        )

    return records


def normalize_profile_url(href: str | None) -> str:
    if not href:
        return ""
    absolute = urljoin(BASE_URL, href)
    parsed = urlparse(absolute)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


def parse_rss(xml_text: str, tag: str) -> list[NoteRecord]:
    root = ElementTree.fromstring(xml_text.encode("utf-8"))
    namespaces = {
        "note": "https://note.com",
        "media": "http://search.yahoo.com/mrss/",
    }
    records: list[NoteRecord] = []

    for item in root.findall("./channel/item"):
        link = item.findtext("link", default="")
        if not is_note_article_href(link):
            continue

        description_html = item.findtext("description", default="")
        description = clean_text(BeautifulSoup(description_html, "html.parser").get_text(" ", strip=True))
        thumbnail_node = item.find("media:thumbnail", namespaces)
        thumbnail = thumbnail_node.text if thumbnail_node is not None and thumbnail_node.text else ""

        records.append(
            NoteRecord(
                url=normalize_article_url(link),
                title=clean_text(item.findtext("title", default="")),
                tags={tag},
                sources={"hashtag_rss_latest"},
                author=clean_text(item.findtext("note:creatorName", default="", namespaces=namespaces)),
                published_at=clean_text(item.findtext("pubDate", default="")),
                thumbnail_url=thumbnail,
                excerpt=description[:500],
            )
        )

    return records


def merge_records(records: Iterable[NoteRecord]) -> list[NoteRecord]:
    merged: dict[str, NoteRecord] = {}
    for record in records:
        existing = merged.get(record.url)
        if existing:
            existing.merge(record)
        else:
            merged[record.url] = record
    return list(merged.values())


def split_list_cell(value: str) -> list[str]:
    return [part.strip() for part in value.split(";") if part.strip()]


def join_list_cell(values: Iterable[str]) -> str:
    return ";".join(sorted(set(value for value in values if value)))


def normalize_row(row: dict[str, str | None]) -> dict[str, str]:
    normalized = {field: clean_text(row.get(field) or "") for field in OUTPUT_FIELDNAMES}
    if not normalized["first_seen"]:
        normalized["first_seen"] = normalized["collected_at"]
    if not normalized["last_seen"]:
        normalized["last_seen"] = normalized["collected_at"]
    return normalized


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [normalize_row(row) for row in reader if row.get("url")]


def renumber_rows(rows: list[dict[str, str]]) -> None:
    for no, row in enumerate(rows, start=1):
        row["no"] = str(no)


def update_master_rows(
    current_rows: list[dict[str, str]],
    master_path: Path,
    collected_at: str,
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    existing_rows = read_csv_rows(master_path)
    rows_by_url: dict[str, dict[str, str]] = {}
    order: list[str] = []

    for row in existing_rows:
        url = row["url"]
        if url not in rows_by_url:
            rows_by_url[url] = row
            order.append(url)

    new_rows: list[dict[str, str]] = []
    for row in current_rows:
        incoming = normalize_row(row)
        url = incoming["url"]
        if not url:
            continue

        incoming["collected_at"] = collected_at
        incoming["first_seen"] = incoming["first_seen"] or collected_at
        incoming["last_seen"] = collected_at

        if url not in rows_by_url:
            rows_by_url[url] = incoming
            order.append(url)
            new_rows.append(incoming.copy())
            continue

        existing = rows_by_url[url]
        existing["first_seen"] = existing["first_seen"] or existing["collected_at"] or collected_at
        existing["last_seen"] = collected_at
        existing["collected_at"] = collected_at
        existing["tags"] = join_list_cell(split_list_cell(existing["tags"]) + split_list_cell(incoming["tags"]))
        existing["sources"] = join_list_cell(
            split_list_cell(existing["sources"]) + split_list_cell(incoming["sources"])
        )

        for field in UPDATE_FROM_LATEST_FIELDS:
            if incoming[field]:
                existing[field] = incoming[field]

    master_rows = [rows_by_url[url] for url in order]
    renumber_rows(master_rows)
    renumber_rows(new_rows)
    return master_rows, new_rows


def write_csv(rows: list[dict[str, str]], path: Path) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def write_excel(rows: list[dict[str, str]], path: Path) -> bool:
    try:
        import pandas as pd
        from openpyxl.styles import Alignment, Font, PatternFill
    except ImportError:
        return False

    df = pd.DataFrame(rows, columns=OUTPUT_FIELDNAMES)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="note_urls", index=False)
        worksheet = writer.sheets["note_urls"]
        header_fill = PatternFill("solid", fgColor="1E2761")
        header_font = Font(color="FFFFFF", bold=True)
        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        width_by_column = {
            "A": 6,
            "B": 48,
            "C": 58,
            "D": 22,
            "E": 34,
            "F": 28,
            "G": 14,
            "H": 12,
            "I": 10,
            "J": 10,
            "K": 20,
            "L": 24,
            "M": 42,
            "N": 70,
            "O": 22,
            "P": 22,
            "Q": 22,
        }
        for letter, width in width_by_column.items():
            worksheet.column_dimensions[letter].width = width
        for row in worksheet.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

    return True


def record_matches_keywords(record: NoteRecord, keywords: list[str]) -> bool:
    if not keywords:
        return True
    haystack = "\n".join(
        [
            record.title,
            record.author,
            record.excerpt,
            " ".join(record.tags),
        ]
    ).lower()
    return any(keyword.lower() in haystack for keyword in keywords)


def collect(args: argparse.Namespace) -> list[NoteRecord]:
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": args.user_agent,
            "Accept-Language": "ja,en-US;q=0.9,en;q=0.8",
        }
    )

    all_records: list[NoteRecord] = []
    sources = set(args.sources)

    for index, tag in enumerate(args.tags, start=1):
        print(f"[{index}/{len(args.tags)}] tag: #{tag}")

        if "popular" in sources:
            url = build_hashtag_url(tag)
            print(f"  fetch popular: {url}")
            html = request_text(session, url, args.timeout)
            records = parse_hashtag_html(html, tag)
            print(f"  popular records: {len(records)}")
            all_records.extend(records)
            time.sleep(args.delay)

        if "rss" in sources:
            url = build_rss_url(tag)
            print(f"  fetch rss latest: {url}")
            xml_text = request_text(session, url, args.timeout)
            records = parse_rss(xml_text, tag)
            print(f"  rss records: {len(records)}")
            all_records.extend(records)
            time.sleep(args.delay)

    merged = merge_records(all_records)
    if args.include_keywords:
        before = len(merged)
        merged = [record for record in merged if record_matches_keywords(record, args.include_keywords)]
        print(f"filtered by keywords: {before} -> {len(merged)}")
    if args.max_records:
        merged = merged[: args.max_records]
    return merged


def read_tags_file(path: Path) -> list[str]:
    tags: list[str] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line.startswith("# "):
                continue
            if line.startswith("#"):
                line = line[1:].strip()
            if line:
                tags.append(line)
    return tags


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Collect public note.com article URLs from hashtag pages and RSS feeds."
    )
    parser.add_argument(
        "--tags",
        nargs="+",
        default=None,
        help="Hashtags to collect. Default: セックスレス",
    )
    parser.add_argument(
        "--tags-file",
        default="",
        help="UTF-8 text file with one hashtag per line. A leading # is optional.",
    )
    parser.add_argument(
        "--sources",
        nargs="+",
        choices=["popular", "rss"],
        default=["popular", "rss"],
        help="Data sources. popular=hashtag page, rss=latest RSS. Default: both.",
    )
    parser.add_argument(
        "--max-records",
        type=int,
        default=0,
        help="Maximum output rows after dedupe. 0 means no limit.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Output directory. Default: ./outputs",
    )
    parser.add_argument(
        "--master-file",
        default="outputs/note_urls_master.csv",
        help="CSV file used for incremental append/dedupe. Default: ./outputs/note_urls_master.csv",
    )
    parser.add_argument(
        "--no-master",
        action="store_true",
        help="Do not update the incremental master CSV/XLSX.",
    )
    parser.add_argument(
        "--include-keywords",
        nargs="+",
        default=[],
        help="Keep only records whose title, author, excerpt, or tags contain any of these keywords.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Delay between requests in seconds. Default: 1.0",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=20,
        help="HTTP timeout in seconds. Default: 20",
    )
    parser.add_argument(
        "--user-agent",
        default=DEFAULT_USER_AGENT,
        help="HTTP User-Agent header.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    script_dir = Path(__file__).resolve().parent

    tags = list(args.tags or [])
    if args.tags_file:
        tags_file = Path(args.tags_file)
        if not tags_file.is_absolute():
            tags_file = script_dir / tags_file
        tags = read_tags_file(tags_file) + tags
    args.tags = unique_keep_order(tags or DEFAULT_TAGS)

    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = script_dir / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    master_path = Path(args.master_file)
    if not master_path.is_absolute():
        master_path = script_dir / master_path
    master_path.parent.mkdir(parents=True, exist_ok=True)

    collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = "_".join(args.tags)
    safe_slug = re.sub(r"[\\/:*?\"<>|\s]+", "_", slug).strip("_") or "note"

    print("note URL collector")
    print(f"tags: {', '.join(args.tags)}")
    print(f"sources: {', '.join(args.sources)}")
    if args.include_keywords:
        print(f"include keywords: {', '.join(args.include_keywords)}")
    print(f"output: {output_dir}")
    if not args.no_master:
        print(f"master: {master_path}")
    print()

    records = collect(args)
    rows = [record.to_row(no, collected_at) for no, record in enumerate(records, start=1)]

    csv_path = output_dir / f"note_{safe_slug}_urls_{timestamp}.csv"
    xlsx_path = output_dir / f"note_{safe_slug}_urls_{timestamp}.xlsx"
    write_csv(rows, csv_path)
    excel_written = write_excel(rows, xlsx_path)

    new_rows: list[dict[str, str]] = []
    master_excel_written = False
    new_csv_path: Path | None = None
    new_xlsx_path: Path | None = None
    if not args.no_master:
        master_rows, new_rows = update_master_rows(rows, master_path, collected_at)
        write_csv(master_rows, master_path)
        master_excel_written = write_excel(master_rows, master_path.with_suffix(".xlsx"))

        if new_rows:
            new_csv_path = output_dir / f"note_{safe_slug}_new_{timestamp}.csv"
            new_xlsx_path = output_dir / f"note_{safe_slug}_new_{timestamp}.xlsx"
            write_csv(new_rows, new_csv_path)
            write_excel(new_rows, new_xlsx_path)

    print()
    print(f"done: {len(rows)} unique URLs")
    print(f"csv: {csv_path}")
    if excel_written:
        print(f"xlsx: {xlsx_path}")
    else:
        print("xlsx: skipped because pandas/openpyxl is not installed")
    if not args.no_master:
        print(f"new in master: {len(new_rows)}")
        if new_csv_path:
            print(f"new csv: {new_csv_path}")
        if new_xlsx_path:
            print(f"new xlsx: {new_xlsx_path}")
        print(f"master csv: {master_path}")
        if master_excel_written:
            print(f"master xlsx: {master_path.with_suffix('.xlsx')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
