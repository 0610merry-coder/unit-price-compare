"""
Google Custom Search API 接続診断ツール
エラー原因を特定するためのテストスクリプト
"""

import requests
import json

API_KEY = "AIzaSyA202qN9LDYDkxqHTX73J21bSO_T7aIpqE"
SEARCH_ENGINE_ID = "d49d2c4b97e66428b"

print("=" * 60)
print("Google Custom Search API 診断テスト")
print("=" * 60)

# テスト1: APIキー単体の有効性確認
print("\n[テスト1] APIキー有効性チェック...")
url = f"https://www.googleapis.com/customsearch/v1?key={API_KEY}&cx={SEARCH_ENGINE_ID}&q=test&num=1"
resp = requests.get(url, timeout=10)
data = resp.json()

print(f"  HTTPステータス: {resp.status_code}")

if resp.status_code == 200:
    print("  ✅ API接続成功！")
    items = data.get("items", [])
    print(f"  取得件数: {len(items)}件")
    if items:
        print(f"  1件目タイトル: {items[0].get('title', '')[:50]}")
else:
    error = data.get("error", {})
    print(f"  ❌ エラーコード: {error.get('code')}")
    print(f"  エラーメッセージ: {error.get('message')}")
    print(f"  詳細: {json.dumps(error.get('errors', []), ensure_ascii=False, indent=2)}")

# テスト2: 知恵袋サイト限定検索
print("\n[テスト2] 知恵袋限定テスト検索...")
url2 = f"https://www.googleapis.com/customsearch/v1?key={API_KEY}&cx={SEARCH_ENGINE_ID}&q=site:chiebukuro.yahoo.co.jp+セックスレス&num=1"
resp2 = requests.get(url2, timeout=10)
data2 = resp2.json()

print(f"  HTTPステータス: {resp2.status_code}")

if resp2.status_code == 200:
    print("  ✅ 検索成功！")
    items2 = data2.get("items", [])
    total = data2.get("searchInformation", {}).get("totalResults", "不明")
    print(f"  総件数（推定）: {total}件")
    if items2:
        print(f"  1件目URL: {items2[0].get('link', '')}")
else:
    error2 = data2.get("error", {})
    print(f"  ❌ エラー: {error2.get('message')}")

print("\n" + "=" * 60)
print("診断完了。この結果をClaudeに貼り付けてください。")
print("=" * 60)
