#!/usr/bin/env node

const fs = require("fs");
const path = require("path");

const ROOT = process.cwd();
const MEMORY = path.join(ROOT, "memory.md");
const SESSION_LOG = path.join(ROOT, "docs", "session-log.md");
const DECISIONS = path.join(ROOT, "docs", "decisions.md");
const KNOWN_ISSUES = path.join(ROOT, "docs", "known-issues.md");

const allowedCategories = new Set([
  "プロジェクト概要",
  "恒久的な開発方針",
  "重要なコマンド",
  "既知の注意点",
  "再発防止メモ",
  "UI/UX方針",
  "テスト方針",
  "公開前チェック",
]);

const forbiddenPatterns = [
  { name: "API_KEY", regex: /API_KEY/i },
  { name: "SECRET", regex: /SECRET/i },
  { name: "TOKEN", regex: /TOKEN/i },
  { name: "PASSWORD", regex: /PASSWORD/i },
  { name: "PRIVATE_KEY", regex: /PRIVATE_KEY/i },
  { name: "BEGIN PRIVATE KEY", regex: /BEGIN PRIVATE KEY/i },
  { name: "Bearer", regex: /\bBearer\b/i },
  { name: ".env", regex: /\.env\b/i },
  { name: "email", regex: /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i },
  { name: "phone", regex: /(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4}/ },
];

function ensureDir(filePath) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
}

function readText(filePath, fallback) {
  if (!fs.existsSync(filePath)) return fallback;
  return fs.readFileSync(filePath, "utf8");
}

function writeText(filePath, content) {
  ensureDir(filePath);
  fs.writeFileSync(filePath, content.replace(/\r\n/g, "\n"), "utf8");
}

function nowDate() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

function dateOnly(date) {
  return String(date || nowDate()).slice(0, 10);
}

function parseArgs() {
  const inputIndex = process.argv.indexOf("--input");
  if (inputIndex >= 0) return { input: process.argv[inputIndex + 1] };
  return {};
}

function readStdin() {
  return fs.readFileSync(0, "utf8");
}

function readSummary() {
  const { input } = parseArgs();
  const rawInput = input ? fs.readFileSync(path.resolve(ROOT, input), "utf8") : readStdin();
  const raw = rawInput.replace(/^\uFEFF/, "");
  if (!raw.trim()) throw new Error("入力JSONが空です。--input または標準入力でJSONを渡してください。");
  const data = JSON.parse(raw);
  data.date = data.date || nowDate();
  return data;
}

function asArray(value) {
  if (Array.isArray(value)) return value.filter(Boolean);
  if (value == null || value === "") return [];
  return [String(value).trim()].filter(Boolean);
}

function bulletList(items) {
  const list = asArray(items);
  return list.length ? list.map((item) => `- ${String(item).trim()}`).join("\n") : "- なし";
}

function scanForbidden(text) {
  const hits = [];
  for (const pattern of forbiddenPatterns) {
    if (pattern.regex.test(text)) hits.push(pattern.name);
  }
  return [...new Set(hits)];
}

function sanitizeText(text) {
  let result = String(text || "");
  for (const pattern of forbiddenPatterns) {
    result = result.replace(pattern.regex, "[REDACTED]");
  }
  return result;
}

function sanitizeValue(value) {
  if (Array.isArray(value)) return value.map(sanitizeValue);
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).map(([key, val]) => [key, sanitizeValue(val)]));
  }
  return sanitizeText(value);
}

function normalizeItem(text) {
  return String(text || "")
    .replace(/^\s*-\s*/, "")
    .replace(/^\d{4}-\d{2}-\d{2}:\s*/, "")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
}

function ensureMemorySkeleton(content) {
  if (content && content.includes("# Project Memory")) return content;
  return `# Project Memory

このファイルは、Codexが次回以降の作業で参照するためのプロジェクト記憶です。
セッション終了時に自動更新されます。

## 自動更新ポリシー

このファイルはCodexにより自動更新される。
ただし、機密情報、個人情報、APIキー、トークン、パスワード、.env の内容、一時的なログ全文、推測にすぎない情報は記録禁止。

## 更新ルール

- 次回以降も使う情報だけを残す
- 一時的な作業ログは残さない
- 機密情報、個人情報、APIキー、トークン、パスワードは記録しない
- 重複する内容は追記せず、既存項目を更新する
- 古くなった情報は削除または更新する

## プロジェクト概要

- 未記入

## 恒久的な開発方針

- 実装前に既存ファイルを読む
- 推測で既存構成を決めつけない
- 依頼範囲外の大規模リファクタリングはしない
- テストを通すためだけの場当たり的修正はしない

## 重要なコマンド

- 未記入

## 既知の注意点

- 未記入

## 再発防止メモ

- 未記入

## UI/UX方針

- 未記入

## テスト方針

- 未記入

## 公開前チェック

- 未記入

## 最新更新

- 未記入
`;
}

function sectionRange(lines, heading) {
  const start = lines.findIndex((line) => line.trim() === `## ${heading}`);
  if (start < 0) return null;
  let end = lines.length;
  for (let i = start + 1; i < lines.length; i += 1) {
    if (/^##\s+/.test(lines[i])) {
      end = i;
      break;
    }
  }
  return { start, end };
}

function upsertMemoryItem(content, category, item, date) {
  const cleanItem = String(item || "").trim();
  if (!cleanItem) return { content, changed: false };

  const heading = allowedCategories.has(category) ? category : "既知の注意点";
  const datedItem = `${date}: ${cleanItem}`;
  const lines = content.split("\n");
  let range = sectionRange(lines, heading);

  if (!range) {
    lines.push("", `## ${heading}`, "", "- 未記入");
    range = sectionRange(lines, heading);
  }

  const sectionLines = lines.slice(range.start + 1, range.end);
  const existingNorms = new Set(sectionLines.filter((line) => line.trim().startsWith("- ")).map(normalizeItem));
  if (existingNorms.has(normalizeItem(cleanItem))) return { content, changed: false };
  if (existingNorms.has(normalizeItem(datedItem))) return { content, changed: false };

  const body = sectionLines.filter((line) => line.trim() !== "- 未記入");
  while (body.length && body[0].trim() === "") body.shift();
  while (body.length && body[body.length - 1].trim() === "") body.pop();
  body.push(`- ${datedItem}`);

  const replacement = ["", ...body, ""];
  const nextLines = [
    ...lines.slice(0, range.start + 1),
    ...replacement,
    ...lines.slice(range.end),
  ];
  return { content: nextLines.join("\n"), changed: true };
}

function updateLatest(content, date, changedItems) {
  const summary = changedItems.length
    ? changedItems.map((item) => `${item.category}: ${item.content}`).join(" / ")
    : "memory.mdへの新規反映なし";
  let next = content;
  const lines = next.split("\n");
  let range = sectionRange(lines, "最新更新");
  if (!range) {
    next += `\n## 最新更新\n\n- ${date}: ${summary}\n`;
    return next;
  }
  const replacement = ["", `- ${date}: ${summary}`, ""];
  return [...lines.slice(0, range.start + 1), ...replacement, ...lines.slice(range.end)].join("\n");
}

function appendSessionLog(summary, memoryChanged, sensitiveHits) {
  const safe = sanitizeValue(summary);
  const block = `

## ${safe.date}

### 実施内容

${bulletList(safe.summary)}

### 変更ファイル

${bulletList(safe.changedFiles)}

### 実行した確認

${bulletList(safe.checks)}

### 未確認事項

${bulletList(safe.openItems)}

### 次回への引き継ぎ

${bulletList(safe.handoff)}

### memory.md反映内容

${sensitiveHits.length ? "- 禁止情報候補を検出したため、自動反映を中止" : bulletList(memoryChanged.map((item) => `${item.category}: ${item.content}`))}
`;
  fs.appendFileSync(SESSION_LOG, block, "utf8");
}

function appendDecisions(summary) {
  const decisions = asArray(summary.decisions);
  if (!decisions.length) return [];
  const date = dateOnly(summary.date);
  const written = [];
  for (const item of decisions) {
    const d = typeof item === "object" ? item : { title: String(item), decision: String(item) };
    const title = d.title || "決定タイトル";
    const block = `

## ${date}: ${title}

### 決定

- ${d.decision || "未記入"}

### 理由

- ${d.reason || "未記入"}

### 影響範囲

- ${d.impact || "未記入"}

### 代替案

- ${d.alternatives || "未記入"}

### 備考

- 自動追記
`;
    fs.appendFileSync(DECISIONS, sanitizeText(block), "utf8");
    written.push(title);
  }
  return written;
}

function appendKnownIssues(summary) {
  const issues = asArray(summary.knownIssues);
  if (!issues.length) return [];
  const date = dateOnly(summary.date);
  const written = [];
  for (const item of issues) {
    const issue = typeof item === "object" ? item : { title: String(item), symptom: String(item) };
    const title = issue.title || "問題タイトル";
    const block = `

## ${date}: ${title}

### 症状

- ${issue.symptom || "未記入"}

### 原因

- ${issue.cause || "未記入"}

### 暫定対応

- ${issue.workaround || "未記入"}

### 恒久対応

- ${issue.permanentFix || "未記入"}

### 再発防止メモ

- ${issue.prevention || "未記入"}
`;
    fs.appendFileSync(KNOWN_ISSUES, sanitizeText(block), "utf8");
    written.push(title);
  }
  return written;
}

function backupMemory() {
  if (!fs.existsSync(MEMORY)) return null;
  const stamp = nowDate().replace(/[-: ]/g, "");
  const backupPath = path.join(ROOT, `memory.md.${stamp}.memory.bak`);
  fs.copyFileSync(MEMORY, backupPath);
  fs.copyFileSync(MEMORY, path.join(ROOT, "memory.md.bak"));
  return backupPath;
}

function main() {
  ensureDir(SESSION_LOG);
  ensureDir(DECISIONS);
  ensureDir(KNOWN_ISSUES);

  const summary = readSummary();
  const memoryCandidates = asArray(summary.memoryCandidates).map((item) =>
    typeof item === "object" ? item : { category: "既知の注意点", content: String(item) }
  );
  const candidateText = JSON.stringify(memoryCandidates);
  const sensitiveHits = scanForbidden(candidateText);

  let memoryChanged = [];
  let backupPath = null;

  if (!fs.existsSync(SESSION_LOG)) writeText(SESSION_LOG, "# Session Log\n");
  if (!fs.existsSync(DECISIONS)) writeText(DECISIONS, "# Decisions\n");
  if (!fs.existsSync(KNOWN_ISSUES)) writeText(KNOWN_ISSUES, "# Known Issues\n");

  if (!sensitiveHits.length) {
    const original = ensureMemorySkeleton(readText(MEMORY, ""));
    let next = original;
    for (const candidate of memoryCandidates) {
      const category = candidate.category || "既知の注意点";
      const content = candidate.content || "";
      const result = upsertMemoryItem(next, category, content, dateOnly(summary.date));
      next = result.content;
      if (result.changed) memoryChanged.push({ category, content });
    }
    next = updateLatest(next, dateOnly(summary.date), memoryChanged);
    if (next !== original) {
      backupPath = backupMemory();
      writeText(MEMORY, next.trimEnd() + "\n");
    }
  }

  appendSessionLog(summary, memoryChanged, sensitiveHits);
  const decisionTitles = appendDecisions(summary);
  const issueTitles = appendKnownIssues(summary);

  const output = {
    ok: !sensitiveHits.length,
    warning: sensitiveHits.length ? `禁止情報候補を検出したため memory.md の自動更新を中止: ${sensitiveHits.join(", ")}` : null,
    backup: backupPath ? path.relative(ROOT, backupPath) : null,
    updated: {
      memory: memoryChanged.map((item) => `${item.category}: ${item.content}`),
      sessionLog: true,
      decisions: decisionTitles,
      knownIssues: issueTitles,
    },
  };

  console.log(JSON.stringify(output, null, 2));
  if (sensitiveHits.length) process.exitCode = 2;

  // フラグファイルを作成（check-memory-updated.js が検出に使う）
  try {
    const flagPath = path.join(ROOT, '.claude', 'memory-updated-flag');
    fs.writeFileSync(flagPath, JSON.stringify({ timestamp: new Date().toISOString(), folder: '' }), 'utf8');
  } catch {}
}

try {
  main();
} catch (error) {
  console.error(`memory update failed: ${error.message}`);
  process.exitCode = 1;
}
