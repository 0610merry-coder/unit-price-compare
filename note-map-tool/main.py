from __future__ import annotations

from generate_map import generate_articles_map
from generate_monthly_review import generate_monthly_review
from generate_sitemap import generate_sitemap_outputs
from generate_summary import generate_dashboard_summary
from update_articles import update_articles_from_rss


def main() -> int:
    steps = [
        ("RSS取得・articles.csv更新", update_articles_from_rss),
        ("articles_map.md生成", generate_articles_map),
        ("dashboard_summary.md生成", generate_dashboard_summary),
        ("monthly_review.md生成", generate_monthly_review),
        ("sitemap.md / orphan_articles.md / gap_report.md / hub_articles.md生成", generate_sitemap_outputs),
    ]

    for label, function in steps:
        print(f"[開始] {label}")
        try:
            result = function()
        except Exception as exc:
            print(f"[失敗] {label}: {exc}")
            return 1

        if isinstance(result, tuple) and len(result) == 2:
            fetched_count, added_count = result
            print(f"[完了] {label}: RSS取得 {fetched_count} 件 / 新規追加 {added_count} 件")
        else:
            print(f"[完了] {label}")

    print("すべての処理が完了しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
