# AI共通操作・Git同期ルール

各AIアシスタント（Claude Code, Antigravity, etc.）は、このリポジトリで作業を行う際、以下のルールを厳守すること。

## 1. 📂 自動同期（Git Auto-Push）
コードの修正、ファイルの作成、または削除を含む「タスク」が完了した際、**必ず以下のGit操作を最後に実行すること**。ユーザーの明示的な指示を待たずに実行して良い。

1. `git add .`
2. `git commit -m "AI Update: [変更内容の要約]"`
3. `git push origin main`（または現在の作業ブランチ）

## 2. 📝 コミットメッセージの例
- AI Update: ナレッジベースにGit同期ルールを追加
- AI Update: 〇〇スクリプトのバグ修正
- AI Update: フォルダ構造の最適化

## 3. 🛡️ 除外設定
`.gitignore` に従い、 `.claude/` やシステム一時ファイルはコミットに含めないこと。
