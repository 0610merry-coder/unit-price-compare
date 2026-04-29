"""
Yahoo!知恵袋 セックスレス関連URL収集ツール
Google Custom Search API を使用
"""

import os
import time
import requests
import pandas as pd
from datetime import datetime
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ============================================================
# 設定（ここを編集してください）
# ============================================================
API_KEY = "AIzaSyA202qN9LDYDkxqHTX73J21bSO_T7aIpqE"           # Google Custom Search API キー
SEARCH_ENGINE_ID = "d49d2c4b97e66428b"  # カスタム検索エンジン ID (cx)

# 検索キーワード一覧（各キーワードで最大100件 = 10ページ×10件）
KEYWORDS = [
    "セックスレス",
    "夫婦 レス 悩み",
    "夫婦 スキンシップ ない",
    "夫婦 関係 冷めた",
    "夫婦 拒否 傷つく",
    "既婚 レス 辛い",
    "産後 レス 夫",
    "夫婦 ベッド 別",
    "夫婦 会話 ない",
    "夫婦 触れない",
    "夫婦 愛情 ない",
    "夫婦 仲 改善",
    "夫婦 関係 修復",
    "夫婦 離婚 セックスレス",
    "夫 拒否 理由",
    "妻 拒否 理由",
    "夫 セックス 嫌がる",
    "妻 セックス 嫌がる",
    "夫 スキンシップ 嫌がる",
    "妻 スキンシップ 嫌がる",
    "レス 夫婦 割合",
    "レス 何年",
    "レス 離婚 理由",
    "レス 解消 きっかけ",
    "レス 解消 方法",
    "レス 話し合い",
    "レス 我慢 限界",
    "レス 浮気 したい",
]

TARGET_SITE = "chiebukuro.yahoo.co.jp"
OUTPUT_FILE = r"C:\Users\user\Desktop\chiebukuro\chiebukuro_sexless_urls.xlsx"
REQUEST_DELAY = 1.0  # APIリクエスト間隔（秒）

# ============================================================


def search_chiebukuro(keyword: str, api_key: str, cx: str) -> list[dict]:
    """1キーワードで最大100件（10ページ）取得"""
    results = []
    base_url = "https://www.googleapis.com/customsearch/v1"

    for start in range(1, 101, 10):  # Google CSE は最大100件（10ページ）まで
        params = {
            "key": api_key,
            "cx": cx,
            "q": f"site:{TARGET_SITE} {keyword}",
            "start": start,
            "num": 10,
            "lr": "lang_ja",
        }

        try:
            resp = requests.get(base_url, params=params, timeout=10)
            data = resp.json()

            if resp.status_code != 200:
                error_msg = data.get("error", {}).get("message", "不明なエラー")
                print(f"  ⚠ APIエラー (start={start}): {error_msg}")
                break

            items = data.get("items", [])
            if not items:
                print(f"  → start={start} 以降は結果なし")
                break

            for item in items:
                results.append({
                    "keyword": keyword,
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", ""),
                })

            print(f"  ✓ start={start}: {len(items)}件取得（累計: {len(results)}件）")
            time.sleep(REQUEST_DELAY)

        except Exception as e:
            print(f"  ✗ エラー (start={start}): {e}")
            break

    return results


def collect_all(api_key: str, cx: str) -> pd.DataFrame:
    """全キーワードで収集しDataFrameを返す"""
    all_results = []
    seen_urls = set()

    for i, keyword in enumerate(KEYWORDS, 1):
        print(f"\n[{i}/{len(KEYWORDS)}] キーワード: 「{keyword}」")
        results = search_chiebukuro(keyword, api_key, cx)

        # 重複URL除去
        before = len(results)
        unique_results = [r for r in results if r["url"] not in seen_urls]
        for r in unique_results:
            seen_urls.add(r["url"])
        after = len(unique_results)

        print(f"  → ユニークURL: {after}件（重複除去: {before - after}件）")
        all_results.extend(unique_results)
        print(f"  → 累計合計: {len(all_results)}件")

    df = pd.DataFrame(all_results)
    df["no"] = range(1, len(df) + 1)
    df = df[["no", "keyword", "title", "url", "snippet"]]
    return df


def save_to_excel(df: pd.DataFrame, output_path: str):
    """Excel出力（フォーマット付き）"""
    # 一時保存
    tmp_path = output_path.replace(".xlsx", "_tmp.xlsx")
    df.to_excel(tmp_path, index=False, sheet_name="URL一覧")

    wb = load_workbook(tmp_path)
    ws = wb.active

    # ヘッダースタイル
    header_fill = PatternFill("solid", start_color="1E2761")
    header_font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align

    # 列幅設定
    col_widths = {"A": 6, "B": 20, "C": 45, "D": 55, "E": 60}
    col_names = {"A": "No", "B": "検索キーワード", "C": "タイトル", "D": "URL", "E": "スニペット"}

    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    # ヘッダー名を日本語に
    for col_letter, name in col_names.items():
        ws[f"{col_letter}1"] = name

    # データ行スタイル
    body_font = Font(name="Arial", size=9)
    url_font = Font(name="Arial", size=9, color="0563C1", underline="single")
    wrap_align = Alignment(vertical="top", wrap_text=True)

    thin = Side(style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row), 1):
        fill_color = "F5F5F5" if row_idx % 2 == 0 else "FFFFFF"
        row_fill = PatternFill("solid", start_color=fill_color)

        for cell in row:
            cell.fill = row_fill
            cell.border = border
            cell.alignment = wrap_align
            if cell.column == 4:  # URL列
                cell.font = url_font
            else:
                cell.font = body_font

    # 行の高さ
    for row in ws.iter_rows(min_row=2):
        ws.row_dimensions[row[0].row].height = 40

    ws.row_dimensions[1].height = 25
    ws.freeze_panes = "A2"

    # サマリーシート追加
    ws_summary = wb.create_sheet("サマリー")
    summary_data = df.groupby("keyword").size().reset_index(name="件数")
    summary_data = summary_data.sort_values("件数", ascending=False)

    ws_summary["A1"] = "キーワード別件数サマリー"
    ws_summary["A1"].font = Font(name="Arial", bold=True, size=12, color="1E2761")
    ws_summary["A2"] = "検索キーワード"
    ws_summary["B2"] = "取得件数"

    for cell in ws_summary["2:2"]:
        cell.fill = PatternFill("solid", start_color="1E2761")
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center")

    for i, (_, row) in enumerate(summary_data.iterrows(), 3):
        ws_summary[f"A{i}"] = row["keyword"]
        ws_summary[f"B{i}"] = row["件数"]
        ws_summary[f"A{i}"].font = Font(name="Arial", size=10)
        ws_summary[f"B{i}"].font = Font(name="Arial", size=10)
        ws_summary[f"B{i}"].alignment = Alignment(horizontal="center")

    total_row = len(summary_data) + 3
    ws_summary[f"A{total_row}"] = "合計"
    ws_summary[f"B{total_row}"] = f"=SUM(B3:B{total_row-1})"
    ws_summary[f"A{total_row}"].font = Font(name="Arial", bold=True)
    ws_summary[f"B{total_row}"].font = Font(name="Arial", bold=True)

    ws_summary.column_dimensions["A"].width = 30
    ws_summary.column_dimensions["B"].width = 12

    # 収集日時をサマリーに記録
    ws_summary[f"A{total_row + 2}"] = f"収集日時: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    ws_summary[f"A{total_row + 2}"].font = Font(name="Arial", size=9, color="888888")

    wb.save(output_path)
    os.remove(tmp_path)
    print(f"\n✅ Excel出力完了: {output_path}")


def main():
    print("=" * 60)
    print("Yahoo!知恵袋 セックスレス関連URL収集ツール")
    print("=" * 60)

    if API_KEY == "YOUR_API_KEY_HERE":
        print("\n❌ エラー: API_KEY を設定してください（スクリプト上部の設定欄）")
        return
    if SEARCH_ENGINE_ID == "YOUR_CSE_ID_HERE":
        print("\n❌ エラー: SEARCH_ENGINE_ID を設定してください（スクリプト上部の設定欄）")
        return

    print(f"\n対象サイト: {TARGET_SITE}")
    print(f"キーワード数: {len(KEYWORDS)}個")
    print(f"最大取得件数（重複前）: {len(KEYWORDS) * 100}件")
    print(f"APIリクエスト数（最大）: {len(KEYWORDS) * 10}回")
    print(f"出力ファイル: {OUTPUT_FILE}")
    print("\n収集開始...\n")

    df = collect_all(API_KEY, SEARCH_ENGINE_ID)

    print(f"\n{'='*60}")
    print(f"収集完了: 合計 {len(df)} 件（ユニークURL）")
    print(f"{'='*60}")

    if len(df) == 0:
        print("❌ データが取得できませんでした。APIキーとCSE IDを確認してください。")
        return

    save_to_excel(df, OUTPUT_FILE)
    print(f"\nキーワード別件数:")
    print(df.groupby("keyword").size().sort_values(ascending=False).to_string())


if __name__ == "__main__":
    main()
