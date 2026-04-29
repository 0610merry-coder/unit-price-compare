#!/usr/bin/env python3
"""Small SERP scraping rank checker.

This tool does not use Custom Search JSON API. It fetches search result HTML,
extracts organic-ish links, and checks the first rank that matches a target
domain or URL path.
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import hashlib
import html
import json
import re
import sys
import time
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, parse_qsl, quote_plus, urlencode, urljoin, urlparse, urlunparse
from urllib.request import Request, urlopen


ENGINE_BASE_URLS = {
    "google": "https://www.google.com",
    "bing": "https://www.bing.com",
    "yahoo_jp": "https://search.yahoo.co.jp",
}

TRACKING_PARAMS = {
    "fbclid",
    "gclid",
    "gbraid",
    "wbraid",
    "mc_cid",
    "mc_eid",
    "yclid",
}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0 Safari/537.36"
)


class SearchBlocked(RuntimeError):
    """Raised when a search engine returns a block or CAPTCHA page."""


class FetchError(RuntimeError):
    """Raised when a SERP page cannot be fetched."""


@dataclass
class Anchor:
    href: str
    text: str


@dataclass
class SearchResult:
    rank: int
    title: str
    url: str


@dataclass
class KeywordCheck:
    checked_at: str
    engine: str
    keyword: str
    target: str
    rank: int | None
    matched_url: str
    matched_title: str
    status: str
    searched_results: int
    searched_pages: int
    note: str


class AnchorCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.anchors: list[Anchor] = []
        self._stack: list[dict[str, object]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        href = ""
        for name, value in attrs:
            if name and name.lower() == "href" and value:
                href = value
                break
        self._stack.append({"href": href, "text": []})

    def handle_data(self, data: str) -> None:
        if self._stack:
            cast_text = self._stack[-1]["text"]
            if isinstance(cast_text, list):
                cast_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "a" or not self._stack:
            return
        item = self._stack.pop()
        href = str(item.get("href", "")).strip()
        text_parts = item.get("text", [])
        text = "".join(text_parts) if isinstance(text_parts, list) else ""
        if href:
            self.anchors.append(Anchor(href=href, text=clean_text(text)))


class TargetMatcher:
    def __init__(self, target: str) -> None:
        raw = target.strip()
        if not raw:
            raise ValueError("target is empty")
        if "://" not in raw:
            raw = "https://" + raw
        parsed = urlparse(raw)
        if not parsed.netloc:
            raise ValueError(f"target must include a domain: {target}")
        self.original = target.strip()
        self.host = normalize_host(parsed.netloc)
        self.path = parsed.path.rstrip("/")

    def matches(self, url: str) -> bool:
        parsed = urlparse(url)
        host = normalize_host(parsed.netloc)
        if not (host == self.host or host.endswith("." + self.host)):
            return False
        if not self.path:
            return True
        path = parsed.path.rstrip("/")
        return path == self.path or path.startswith(self.path + "/")


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def normalize_host(host: str) -> str:
    host = host.lower().split("@")[-1].split(":")[0].strip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def canonicalize_result_url(url: str) -> str | None:
    url = html.unescape(url).strip()
    if not url:
        return None
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    query_items = []
    for key, value in parse_qsl(parsed.query, keep_blank_values=True):
        lower_key = key.lower()
        if lower_key.startswith("utm_") or lower_key in TRACKING_PARAMS:
            continue
        query_items.append((key, value))
    path = parsed.path or "/"
    return urlunparse(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            path,
            "",
            urlencode(query_items, doseq=True),
            "",
        )
    )


def dedupe_key(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((parsed.scheme, parsed.netloc, path, "", parsed.query, ""))


def decode_bing_redirect(value: str) -> str:
    value = html.unescape(value)
    if value.startswith("a1"):
        encoded = value[2:]
        encoded += "=" * ((4 - len(encoded) % 4) % 4)
        try:
            decoded = base64.urlsafe_b64decode(encoded.encode("ascii"))
            return decoded.decode("utf-8", errors="ignore")
        except Exception:
            return value
    return value


def first_external_candidate(href: str, engine: str) -> str | None:
    base_url = ENGINE_BASE_URLS[engine]
    absolute = urljoin(base_url, html.unescape(href))
    parsed = urlparse(absolute)
    params = parse_qs(parsed.query)

    redirect_keys = ("q", "url", "u", "r", "ru", "RU")
    for key in redirect_keys:
        for candidate in params.get(key, []):
            candidate = decode_bing_redirect(candidate)
            if candidate.startswith(("http://", "https://")):
                return candidate

    if parsed.scheme in {"http", "https"}:
        return absolute
    return None


def is_engine_internal_url(url: str, engine: str) -> bool:
    parsed = urlparse(url)
    host = normalize_host(parsed.netloc)
    path = parsed.path.lower()

    if engine == "google":
        internal_suffixes = (
            "google.com",
            "google.co.jp",
            "googleusercontent.com",
            "gstatic.com",
        )
        return host.endswith(internal_suffixes)
    if engine == "bing":
        return host == "bing.com" or host.endswith(".bing.com")
    if engine == "yahoo_jp":
        return host.endswith("search.yahoo.co.jp")
    return False


def parse_serp_html(html_text: str, engine: str) -> list[SearchResult]:
    if engine == "bing":
        strict_results = parse_bing_algo_blocks(html_text)
        if strict_results:
            return strict_results

    collector = AnchorCollector()
    collector.feed(html_text)

    results: list[SearchResult] = []
    seen: set[str] = set()
    for anchor in collector.anchors:
        candidate = first_external_candidate(anchor.href, engine)
        if not candidate:
            continue
        normalized = canonicalize_result_url(candidate)
        if not normalized or is_engine_internal_url(normalized, engine):
            continue
        key = dedupe_key(normalized)
        if key in seen:
            continue
        title = anchor.text or normalized
        if should_skip_anchor_text(title):
            continue
        seen.add(key)
        results.append(SearchResult(rank=len(results) + 1, title=title, url=normalized))
    return results


def parse_bing_algo_blocks(html_text: str) -> list[SearchResult]:
    results: list[SearchResult] = []
    seen: set[str] = set()
    block_pattern = re.compile(
        r"<li\b[^>]*class=[\"'][^\"']*\bb_algo\b[^\"']*[\"'][^>]*>(.*?)</li>",
        flags=re.IGNORECASE | re.DOTALL,
    )
    href_pattern = re.compile(
        r"<h2\b[^>]*>.*?<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>",
        flags=re.IGNORECASE | re.DOTALL,
    )

    for block in block_pattern.findall(html_text):
        match = href_pattern.search(block)
        if not match:
            continue
        href, title_html = match.groups()
        candidate = first_external_candidate(href, "bing")
        if not candidate:
            continue
        normalized = canonicalize_result_url(candidate)
        if not normalized or is_engine_internal_url(normalized, "bing"):
            continue
        key = dedupe_key(normalized)
        if key in seen:
            continue
        title = clean_text(re.sub(r"<[^>]+>", " ", title_html)) or normalized
        seen.add(key)
        results.append(SearchResult(rank=len(results) + 1, title=title, url=normalized))
    return results


def should_skip_anchor_text(title: str) -> bool:
    lowered = title.strip().lower()
    skip_values = {
        "",
        "cached",
        "similar",
        "translate this page",
        "images",
        "videos",
        "news",
        "maps",
        "shopping",
    }
    return lowered in skip_values


def build_search_url(
    engine: str,
    keyword: str,
    offset: int,
    per_page: int,
    language: str,
    country: str,
    market: str,
) -> str:
    if engine == "google":
        params = {
            "q": keyword,
            "num": str(per_page),
            "start": str(offset),
            "hl": language,
            "gl": country,
            "pws": "0",
        }
        return "https://www.google.com/search?" + urlencode(params)
    if engine == "bing":
        params = {
            "q": keyword,
            "count": str(per_page),
            "first": str(offset + 1),
            "mkt": market,
        }
        return "https://www.bing.com/search?" + urlencode(params)
    if engine == "yahoo_jp":
        params = {
            "p": keyword,
            "ei": "UTF-8",
            "b": str(offset + 1),
            "n": str(per_page),
        }
        return "https://search.yahoo.co.jp/search?" + urlencode(params)
    raise ValueError(f"Unsupported engine: {engine}")


def fetch_html(url: str, timeout: float) -> str:
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ja,en-US;q=0.8,en;q=0.6",
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read()
            encoding = response.headers.get_content_charset() or "utf-8"
            text = body.decode(encoding, errors="replace")
    except HTTPError as exc:
        if exc.code in {403, 429, 503}:
            raise SearchBlocked(f"HTTP {exc.code}: blocked or rate-limited") from exc
        raise FetchError(f"HTTP {exc.code}: {exc.reason}") from exc
    except URLError as exc:
        raise FetchError(str(exc.reason)) from exc

    if looks_blocked(text):
        raise SearchBlocked("CAPTCHA or unusual-traffic page detected")
    return text


def looks_blocked(text: str) -> bool:
    lowered = text.lower()
    markers = (
        "our systems have detected unusual traffic",
        "unusual traffic from your computer network",
        "/sorry/index",
        "detected unusual traffic",
        "captcha",
        "recaptcha",
        "g-recaptcha",
        "verify you are human",
        "httpservice/retry/enablejs",
        "enable javascript",
        "javascript を有効にしてください",
        "javascriptを有効にしてください",
    )
    return any(marker in lowered for marker in markers)


def merge_results(existing: list[SearchResult], page_results: Iterable[SearchResult], max_rank: int) -> None:
    seen = {dedupe_key(result.url) for result in existing}
    for result in page_results:
        key = dedupe_key(result.url)
        if key in seen:
            continue
        seen.add(key)
        existing.append(SearchResult(rank=len(existing) + 1, title=result.title, url=result.url))
        if len(existing) >= max_rank:
            break


def find_match(results: Iterable[SearchResult], matcher: TargetMatcher) -> SearchResult | None:
    for result in results:
        if matcher.matches(result.url):
            return result
    return None


def safe_slug(value: str) -> str:
    digest = hashlib.sha1(value.encode("utf-8")).hexdigest()[:8]
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", value).strip("_")[:40]
    return f"{slug or 'keyword'}_{digest}"


def save_html(output_dir: Path, engine: str, keyword: str, page_number: int, html_text: str) -> Path:
    html_dir = output_dir / "html"
    html_dir.mkdir(parents=True, exist_ok=True)
    path = html_dir / f"{engine}_{safe_slug(keyword)}_page{page_number:02d}.html"
    path.write_text(html_text, encoding="utf-8")
    return path


def check_keyword(
    *,
    keyword: str,
    matcher: TargetMatcher,
    engine: str,
    max_rank: int,
    per_page: int,
    sleep_seconds: float,
    timeout: float,
    language: str,
    country: str,
    market: str,
    output_dir: Path,
    should_save_html: bool,
    html_files: list[Path],
) -> KeywordCheck:
    checked_at = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    results: list[SearchResult] = []
    searched_pages = 0
    notes: list[str] = []

    try:
        if html_files:
            for html_file in html_files:
                html_text = html_file.read_text(encoding="utf-8", errors="replace")
                page_results = parse_serp_html(html_text, engine)
                merge_results(results, page_results, max_rank)
                searched_pages += 1
        else:
            offsets = range(0, max_rank, per_page)
            for page_index, offset in enumerate(offsets, start=1):
                url = build_search_url(engine, keyword, offset, per_page, language, country, market)
                html_text = fetch_html(url, timeout=timeout)
                if should_save_html:
                    path = save_html(output_dir, engine, keyword, page_index, html_text)
                    notes.append(f"saved_html={path}")
                page_results = parse_serp_html(html_text, engine)
                merge_results(results, page_results, max_rank)
                searched_pages += 1
                if find_match(results, matcher):
                    break
                if len(results) >= max_rank:
                    break
                if sleep_seconds > 0:
                    time.sleep(sleep_seconds)
    except SearchBlocked as exc:
        return KeywordCheck(
            checked_at=checked_at,
            engine=engine,
            keyword=keyword,
            target=matcher.original,
            rank=None,
            matched_url="",
            matched_title="",
            status="blocked",
            searched_results=len(results),
            searched_pages=searched_pages,
            note=str(exc),
        )
    except (FetchError, OSError) as exc:
        return KeywordCheck(
            checked_at=checked_at,
            engine=engine,
            keyword=keyword,
            target=matcher.original,
            rank=None,
            matched_url="",
            matched_title="",
            status="error",
            searched_results=len(results),
            searched_pages=searched_pages,
            note=str(exc),
        )

    matched = find_match(results, matcher)
    if matched:
        return KeywordCheck(
            checked_at=checked_at,
            engine=engine,
            keyword=keyword,
            target=matcher.original,
            rank=matched.rank,
            matched_url=matched.url,
            matched_title=matched.title,
            status="found",
            searched_results=len(results),
            searched_pages=searched_pages,
            note="; ".join(notes),
        )
    if not results:
        return KeywordCheck(
            checked_at=checked_at,
            engine=engine,
            keyword=keyword,
            target=matcher.original,
            rank=None,
            matched_url="",
            matched_title="",
            status="no_results",
            searched_results=0,
            searched_pages=searched_pages,
            note="no organic result links were extracted; the search engine may have returned a JavaScript, CAPTCHA, or unsupported SERP page",
        )
    return KeywordCheck(
        checked_at=checked_at,
        engine=engine,
        keyword=keyword,
        target=matcher.original,
        rank=None,
        matched_url="",
        matched_title="",
        status="not_found",
        searched_results=len(results),
        searched_pages=searched_pages,
        note=f"not found in top {max_rank}" + (("; " + "; ".join(notes)) if notes else ""),
    )


def load_keywords(args: argparse.Namespace) -> list[str]:
    keywords: list[str] = []
    for value in args.keywords or []:
        keywords.append(value)
    for value in args.keyword_args or []:
        keywords.append(value)
    if args.keywords_file:
        for line in args.keywords_file.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                keywords.append(line)
    if args.html_file and not keywords:
        keywords.append(args.html_file[0].stem)

    seen: set[str] = set()
    unique: list[str] = []
    for keyword in keywords:
        keyword = keyword.strip()
        if keyword and keyword not in seen:
            seen.add(keyword)
            unique.append(keyword)
    return unique


def write_outputs(output_dir: Path, checks: list[KeywordCheck], engine: str) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = output_dir / f"seo_rank_{engine}_{timestamp}.csv"
    json_path = output_dir / f"seo_rank_{engine}_{timestamp}.json"

    fieldnames = list(asdict(checks[0]).keys()) if checks else []
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for check in checks:
            writer.writerow(asdict(check))

    json_path.write_text(
        json.dumps([asdict(check) for check in checks], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return csv_path, json_path


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scrape search result HTML and check a target domain/URL rank.",
    )
    parser.add_argument("--target", required=True, help="Target domain or URL, e.g. example.com/blog")
    parser.add_argument("--engine", choices=("google", "bing", "yahoo_jp"), default="google")
    parser.add_argument("--keyword", dest="keywords", action="append", help="Keyword to check. Can be repeated.")
    parser.add_argument("--keywords-file", type=Path, help="UTF-8 text file with one keyword per line.")
    parser.add_argument("keyword_args", nargs="*", help="Keywords can also be passed as positional args.")
    parser.add_argument("--max-rank", type=int, default=50, help="Maximum rank depth to inspect. Default: 50.")
    parser.add_argument("--per-page", type=int, default=10, help="Results requested per page. Default: 10.")
    parser.add_argument("--sleep", type=float, default=8.0, help="Seconds to wait between SERP requests.")
    parser.add_argument("--timeout", type=float, default=20.0, help="Network timeout in seconds.")
    parser.add_argument("--language", default="ja", help="Google hl parameter. Default: ja.")
    parser.add_argument("--country", default="jp", help="Google gl parameter. Default: jp.")
    parser.add_argument("--market", default="ja-JP", help="Bing market parameter. Default: ja-JP.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--save-html", action="store_true", help="Save fetched SERP HTML for debugging.")
    parser.add_argument(
        "--html-file",
        type=Path,
        action="append",
        help="Parse saved SERP HTML instead of fetching. Repeat for page 1, page 2, ...",
    )
    return parser


def validate_args(args: argparse.Namespace) -> None:
    if args.max_rank < 1:
        raise ValueError("--max-rank must be 1 or larger")
    if args.max_rank > 100:
        raise ValueError("--max-rank is capped at 100 for this tool")
    if args.per_page < 1 or args.per_page > 10:
        raise ValueError("--per-page must be between 1 and 10")
    if args.sleep < 0:
        raise ValueError("--sleep cannot be negative")
    if args.html_file:
        missing = [str(path) for path in args.html_file if not path.exists()]
        if missing:
            raise ValueError("HTML file not found: " + ", ".join(missing))


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    try:
        validate_args(args)
        matcher = TargetMatcher(args.target)
        keywords = load_keywords(args)
        if not keywords:
            raise ValueError("Please pass --keyword, --keywords-file, or positional keywords.")
    except ValueError as exc:
        parser.error(str(exc))

    checks: list[KeywordCheck] = []
    html_files = args.html_file or []

    for keyword in keywords:
        print(f"Checking [{args.engine}] {keyword}", flush=True)
        check = check_keyword(
            keyword=keyword,
            matcher=matcher,
            engine=args.engine,
            max_rank=args.max_rank,
            per_page=args.per_page,
            sleep_seconds=args.sleep,
            timeout=args.timeout,
            language=args.language,
            country=args.country,
            market=args.market,
            output_dir=args.output_dir,
            should_save_html=args.save_html,
            html_files=html_files,
        )
        checks.append(check)
        if check.status == "found":
            print(f"  found: rank {check.rank} -> {check.matched_url}", flush=True)
        else:
            print(f"  {check.status}: {check.note}", flush=True)

    csv_path, json_path = write_outputs(args.output_dir, checks, args.engine)
    print(f"CSV:  {csv_path}")
    print(f"JSON: {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
