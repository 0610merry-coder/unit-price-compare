# Yahoo!知恵袋データ Excel化ツール

Yahoo!知恵袋の正式提供データ、または利用許可を得たURLリストから、指定のExcel列に整形するPythonツールです。

このツールは検索結果ページを自動巡回してURLを大量収集する機能、robots.txtやアクセス制限を回避する機能、CAPTCHA回避、プロキシローテーション等は含みません。

## 出力列

| No. | 質問の要約（1行で） | 閲覧数 | 回答数 | 回答の質（○/△/×） | ベストアンサー要約（未設定は代表回答） | 悩みのタイプ分類 | 質問URL | 質問者⇒男性側or女性側 |
|---:|---|---:|---:|---|---|---|---|---|

## セットアップ

```powershell
cd "C:\Users\user\Desktop\AI作業用フォルダ\02_出力（AIの生成物）\03-コード・スクリプト・ツール類\chiebukuro-excel-tool"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 正式データCSV/TSVからExcel化

NTTデータ等から受領したCSV/TSVを使う場合はこちらを使います。

```powershell
py .\chiebukuro_excel_tool.py official `
  --questions ".\questions.tsv" `
  --answers ".\answers.tsv" `
  --keyword "セックスレス" `
  --limit 1500 `
  --output ".\chiebukuro_sexless.xlsx"
```

`--answers` は任意です。質問ファイル内にベストアンサー本文や回答本文が含まれている場合は、質問ファイルだけでも動きます。

## 許可済みURLリストから取得

利用許可を得たURLだけを `urls.txt` に1行1URLで入れてください。

## HTMLやテキストから `urls.txt` を作る

検索結果ページの保存HTML、メモ帳に貼ったテキスト、CSVなどから、知恵袋の質問詳細URLだけを抜き出せます。

### まず一番簡単な実行方法

`search_results.txt` にURLを含むテキストやHTMLを入れて、`run_extract_urls_example.cmd` を実行してください。

```cmd
run_extract_urls_example.cmd
```

### 直接コマンドで実行する場合

```cmd
py .\chiebukuro_excel_tool.py extract-urls --input ".\search_results.txt" --output ".\urls.txt" --limit 2000
```

入力ファイルは `.txt` `.html` `.csv` など何でも構いません。中に `question_detail/q...` のURL文字列が入っていれば抽出します。

### まず一番簡単な実行方法

`run_urls_example.cmd` をダブルクリックするか、コマンドプロンプトで実行してください。

```cmd
run_urls_example.cmd
```

### 直接コマンドで実行する場合

`cmd` と PowerShell では改行継続の書き方が違います。迷うときは1行で実行してください。

```cmd
py .\chiebukuro_excel_tool.py urls --urls ".\urls.txt" --i-have-permission --keyword "セックスレス" --limit 1500 --delay-min 10 --delay-max 30 --output ".\chiebukuro_sexless.xlsx"
```

必要なときだけ `--category` を付けてください。カテゴリで絞り込まない場合は省略できます。

PowerShellで複数行にしたい場合だけ、行末にバッククォート `` ` `` を置いてください。

```powershell
py .\chiebukuro_excel_tool.py urls `
  --urls ".\urls.txt" `
  --i-have-permission `
  --keyword "セックスレス" `
  --limit 1500 `
  --delay-min 10 `
  --delay-max 30 `
  --output ".\chiebukuro_sexless.xlsx"
```

URL取得モードは次の安全寄りの動作をします。

- `--i-have-permission` がないと実行しません。
- 各URLの `robots.txt` を確認し、許可されないURLはスキップします。
- 取得済みHTMLを `.cache` に保存し、再実行時はキャッシュを使います。
- デフォルトで低頻度アクセスにしています。

## 分類の考え方

性別・立場は本文に明示がある場合だけ `男性側` / `女性側` に寄せます。判断材料が弱い場合は `不明` にします。

回答の質は簡易ルールです。

- `○`: 具体的で一定量の説明がある
- `△`: 短いが参考になる可能性がある
- `×`: 回答なし、極端に短い、冷やかし寄り

最終公開・納品前には、Excel上で人間チェックする前提で使ってください。
