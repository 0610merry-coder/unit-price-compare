# note-map-tool

noteのRSSから記事一覧を取得し、CSVで人間が育てる「記事マップ」の土台を作るローカルツールです。

非公式APIやスクレイピングは使わず、`config.yml` に設定したRSSだけを読み込みます。既存の `data/articles.csv` に同じURLがある記事は重複追加せず、CSV上で人間が入力・修正した値も上書きしません。

## セットアップ

```bash
pip install -r requirements.txt
```

## 基本の使い方

```bash
python update_articles.py
python generate_map.py
python generate_summary.py
python generate_monthly_review.py
python generate_sitemap.py
```

まとめて実行する場合:

```bash
python main.py
```

`main.py` は以下を順番に実行します。

1. RSS取得・`articles.csv` 更新
2. `articles_map.md` 生成
3. `dashboard_summary.md` 生成
4. `monthly_review.md` 生成
5. `sitemap.md` 生成
6. `orphan_articles.md` 生成
7. `gap_report.md` 生成

## 設定

`config.yml` でRSS URLとタイムゾーンを設定します。

```yaml
note_rss_url: "https://note.com/yasuyasu_02/rss"
timezone: "Asia/Tokyo"
```

## articles.csv

`data/articles.csv` は記事管理の中心です。

```csv
id,title,url,published_at,summary,category,role,paid_or_free,cta_exists,cta_to,next_article_1,next_article_2,priority,memo,status,hub_article
```

RSS更新時に自動で入る主な列:

- `id`
- `title`
- `url`
- `published_at`
- `summary`
- `category`
- `role`
- `cta_exists`
- `priority`
- `status`

人間が育てる列:

- `paid_or_free`
- `cta_to`
- `next_article_1`
- `next_article_2`
- `memo`
- `hub_article`

既存URLの行はRSS更新時に上書きしないため、CSV上で修正した分類・導線・メモは保持されます。

## edges.csv

`data/edges.csv` は記事同士の関係性を手動で管理します。

```csv
source_id,target_id,relation_type,strength,memo
```

`source_id` と `target_id` には `articles.csv` の `id` を入れてください。

`relation_type` の例:

- 深掘り
- 共感補強
- 誤解修正
- 行動移行
- 販売導線
- 関連記事

`strength` は以下を想定しています。

- `strong`: 太い線
- `normal`: 通常線
- `weak`: 点線

## 生成されるファイル

- `output/articles_map.md`: roleごとの記事マップ
- `output/dashboard_summary.md`: 全体サマリー
- `output/monthly_review.md`: 今月の記事と見直し候補
- `output/sitemap.md`: Mermaid形式の全体記事ネットワーク図
- `output/theme_maps/`: categoryごとのMermaid図
- `output/orphan_articles.md`: 孤立記事レポート
- `output/gap_report.md`: 入口記事から有料導線・商品記事へ到達しない記事

## 分類ルールの編集

仮分類は `common.py` の以下の辞書で管理しています。

- `CATEGORY_KEYWORDS`
- `ROLE_KEYWORDS`
- `CTA_KEYWORDS`

新しいキーワードを追加したい場合は、該当するリストに語句を追加してください。

## 注意

- RSSから取得できない項目は空欄になります。
- `published_at` はできるだけ日時として解釈しますが、RSS側の形式によっては空欄になることがあります。
- Mermaid図は `edges.csv` が空でも生成されます。その場合は「まだ記事間の接続が設定されていません」と表示します。
- CSVはUTF-8で読み書きします。

