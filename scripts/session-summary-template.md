# Session Summary Template

セッション終了時に `.codex/session-summary.json` を以下の形式で作成し、`node scripts/update-memory.js --input .codex/session-summary.json` を実行する。

```json
{
  "date": "YYYY-MM-DD HH:mm",
  "summary": ["今回実施したこと"],
  "changedFiles": ["変更ファイル"],
  "checks": ["実行したテストや確認"],
  "openItems": ["未確認事項"],
  "handoff": ["次回への引き継ぎ"],
  "memoryCandidates": [
    {
      "category": "恒久的な開発方針",
      "content": "次回以降も使うべき記憶",
      "reason": "なぜmemory.mdに残すべきか"
    }
  ],
  "decisions": [
    {
      "title": "決定タイトル",
      "decision": "決定内容",
      "reason": "理由",
      "impact": "影響範囲",
      "alternatives": "代替案"
    }
  ],
  "knownIssues": [
    {
      "title": "問題タイトル",
      "symptom": "症状",
      "cause": "原因",
      "workaround": "暫定対応",
      "permanentFix": "恒久対応",
      "prevention": "再発防止"
    }
  ]
}
```
