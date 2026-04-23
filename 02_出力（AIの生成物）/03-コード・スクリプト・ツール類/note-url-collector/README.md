# note URL collector

note.com の公開タグページとタグRSSから、記事URLをCSV/Excelへ収集するツールです。

`note.com/robots.txt` で `/search` と `/api` はクロール禁止なので、このツールは使いません。初版では `#セックスレス` の人気記事ページとRSS新着を集めます。

## 実行方法

PowerShellでこのフォルダに移動します。

```powershell
cd "C:\Users\user\Desktop\AI作業用フォルダ\02_出力（AIの生成物）\03-コード・スクリプト・ツール類\note-url-collector"
```

通常実行:

```powershell
python .\note_collector.py
```

結果は `outputs` フォルダに出ます。

- `note_セックスレス_urls_YYYYMMDD_HHMMSS.csv`
- `note_セックスレス_urls_YYYYMMDD_HHMMSS.xlsx`
- `note_urls_master.csv`
- `note_urls_master.xlsx`

`note_urls_master.*` は差分蓄積用のマスターです。再実行すると、URLが未登録の記事だけを追加し、既存URLは重複追加しません。新規追加分だけのファイルも `note_セックスレス_new_YYYYMMDD_HHMMSS.*` として出ます。

## 追加タグも集める

```powershell
python .\note_collector.py --tags セックスレス セックスレス解消 夫婦関係
```

## タグリストから地道に集める

`tags_sexless_related.txt` に1行1タグで候補を入れています。

```powershell
python .\note_collector.py --tags-file .\tags_sexless_related.txt
```

関連タグを広げると件数は増えますが、話題がズレた記事も混ざります。セックスレス関連だけに寄せたい場合は、キーワードフィルタを使います。

```powershell
python .\note_collector.py --tags-file .\tags_sexless_related.txt --include-keywords セックスレス 夫婦レス 産後レス 夜の営み 性生活 夫婦生活
```

## 新着RSSだけ集める

```powershell
python .\note_collector.py --sources rss
```

## 差分だけ確認する

通常実行でマスター更新と新規分ファイルの出力を同時に行います。

```powershell
python .\note_collector.py
```

2回目以降、同じ記事しか見つからない場合は `new in master: 0` になります。

## 件数を絞る

```powershell
python .\note_collector.py --max-records 50
```

## 注意

- ログイン不要の公開ページだけを対象にしています。
- noteの検索ページ `/search` と内部API `/api` は使いません。
- 1タグにつき、人気ページは約50件、RSS新着は約25件です。
- 本文全文の大量取得ではなく、URL・タイトル・作者名・公開日・スキ数などの一覧化が目的です。
- 1000件以上を狙う場合は、複数タグで広く拾い、日を分けてRSS新着を蓄積する運用が現実的です。
