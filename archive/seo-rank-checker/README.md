# SEO検索順位チェッカー

Google Custom Search JSON APIは使わず、検索結果HTMLを取得して順位を抽出する小さなCLIツールです。

## できること

- `google` / `bing` / `yahoo_jp` の検索結果HTMLを取得
- 指定したドメイン、またはURL配下が何位に出ているか確認
- 複数キーワードを一括チェック
- CSVとJSONで保存
- ブロック時の確認用に検索結果HTMLを保存
- 手動で保存したHTMLファイルの解析

## 使い方

PowerShellでこのフォルダに移動します。

```powershell
cd "C:\Users\user\Desktop\AI作業用フォルダ\02_出力（AIの生成物）\03-コード・スクリプト・ツール類\seo-rank-checker"
```

単発チェック:

```powershell
python .\seo_rank_checker.py --engine google --target example.com --keyword "セックスレス 改善"
```

複数キーワード:

```powershell
python .\seo_rank_checker.py --engine google --target example.com --keywords-file .\keywords_sample.txt
```

50位まで見る:

```powershell
python .\seo_rank_checker.py --engine google --target example.com --keywords-file .\keywords_sample.txt --max-rank 50
```

URL配下だけを対象にする:

```powershell
python .\seo_rank_checker.py --engine google --target "note.com/yasuyasu_02" --keyword "セックスレス note"
```

Googleが止まりやすい場合はBingで動作確認できます。

```powershell
python .\seo_rank_checker.py --engine bing --target example.com --keyword "セックスレス 改善"
```

結果は `outputs` フォルダに出ます。

- `seo_rank_google_YYYYMMDD_HHMMSS.csv`
- `seo_rank_google_YYYYMMDD_HHMMSS.json`

CSVの `status` は次の意味です。

- `found`: 対象URLが見つかった
- `not_found`: 検索結果リンクは取れたが、指定順位内に対象URLがなかった
- `blocked`: CAPTCHAやブロックページが返った
- `no_results`: 検索結果リンク自体を抽出できなかった
- `error`: 通信エラーなどで取得できなかった

## 毎日自動で実行する

まず `rank_config.json` を編集します。

```json
{
  "engine": "google",
  "maxRank": 50,
  "sleepSeconds": 8,
  "saveHtml": false,
  "outputDir": "outputs",
  "pythonPath": "python",
  "targets": [
    {
      "name": "site1",
      "target": "example.com",
      "keywordsFile": "keywords.txt",
      "enabled": true
    },
    {
      "name": "site2",
      "target": "example.net",
      "keywordsFile": "keywords_site2.txt",
      "enabled": true
    }
  ]
}
```

次に、各サイトの `keywordsFile` に、調べたい検索キーワードを1行1つで入れます。

```text
セックスレス 改善
夫婦 レス 解消
```

手動で1回テスト実行:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_daily.ps1
```

毎日9:00に実行するよう登録:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup_daily_task.ps1 -At "09:00"
```

登録を消す:

```powershell
powershell -ExecutionPolicy Bypass -File .\remove_daily_task.ps1
```

自動実行のログは `logs` フォルダ、順位結果は `outputs` フォルダに出ます。

複数サイト設定では、結果はサイトごとに分かれます。

- `outputs/site1/seo_rank_google_YYYYMMDD_HHMMSS.csv`
- `outputs/site2/seo_rank_google_YYYYMMDD_HHMMSS.csv`

サイトごとに検索エンジンや順位深度を変えたい場合は、各 `targets` の中に `engine` や `maxRank` を追加します。

```json
{
  "name": "site2",
  "target": "example.net",
  "keywordsFile": "keywords_site2.txt",
  "engine": "bing",
  "maxRank": 30,
  "enabled": true
}
```

## ブロック対策用の確認

検索結果HTMLを保存しながら実行:

```powershell
python .\seo_rank_checker.py --engine google --target example.com --keyword "セックスレス 改善" --save-html
```

保存したHTMLをあとから解析:

```powershell
python .\seo_rank_checker.py --engine google --target example.com --keyword "セックスレス 改善" --html-file .\outputs\html\google_keyword_xxxxxxxx_page01.html
```

複数ページ分を手動保存した場合は、1ページ目から順に `--html-file` を並べます。

## 注意

- 検索画面のHTML構造は変わるため、順位は「実用上の目安」です。
- Googleは自動取得をブロックしやすいです。CAPTCHAや「unusual traffic」が出た場合、このツールは停止します。
- `no_results` はランク外ではありません。GoogleがJavaScript必須ページやCAPTCHAページを返した場合などに出ます。
- CAPTCHA回避、ログイン回避、プロキシローテーションのような回避処理は入れていません。
- 既定ではページ取得ごとに8秒待ちます。大量キーワードを短時間で回さないでください。
- 検索順位は地域、端末、履歴、パーソナライズ、広告、検索結果機能で変動します。
