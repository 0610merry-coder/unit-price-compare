#!/usr/bin/env node
'use strict';

const fs   = require('fs');
const path = require('path');

function readHookInput() {
  try {
    const raw = fs.readFileSync(0, 'utf8').replace(/^﻿/, '');
    if (!raw.trim()) return {};
    return JSON.parse(raw);
  } catch { return {}; }
}

function collectText(value, depth = 0) {
  if (depth > 8 || value == null) return '';
  if (typeof value === 'string') return value;
  if (Array.isArray(value)) return value.map(item => collectText(item, depth + 1)).join('\n');
  if (typeof value === 'object') {
    return Object.entries(value)
      .filter(([key]) => /response|message|content|text|transcript|output|final|raw/i.test(key))
      .map(([, item]) => collectText(item, depth + 1))
      .join('\n');
  }
  return '';
}

function main() {
  const input = readHookInput();

  // 無限ループ防止: stop_hook_activeがtrueなら既にプロンプト済み
  if (input.stop_hook_active === true) process.exit(0);

  const text = collectText(input);
  if (text.includes('MEMORY_MIN_DONE')) process.exit(0);

  // MEMORY_MIN_DONEがない → ブロックしてClaudeにmemory最小更新を促す
  const output = {
    hookSpecificOutput: {
      hookEventName: 'Stop',
      additionalContext: [
        'セッション終了前にmemory.mdの最小更新確認が未完了です。',
        '',
        '以下の基準で記録すべき情報があるか判定してください：',
        '1. 次回以降も使う / 2. 1週間後にも有効 / 3. 既存memory.mdにない',
        '4. 1行で表現できる / 5. 記録しないと同じミスが起きる可能性がある',
        '',
        '記録すべき情報がある場合:',
        '  .claude/memory-candidates.json を作成し、',
        '  node scripts/update-memory-min.js --input .claude/memory-candidates.json を実行する',
        '',
        '記録すべき情報がない場合: そのまま MEMORY_MIN_DONE を最終応答に含める',
        '',
        '作業ログ・変更ファイル一覧・詳細経緯・一時TODOは記録しないでください。',
        '最大3項目まで。',
      ].join('\n')
    }
  };

  process.stdout.write(JSON.stringify(output) + '\n');
  process.exit(2);
}

try {
  main();
} catch (error) {
  try {
    const logDir = path.join(process.cwd(), '.claude', 'hook-logs');
    fs.mkdirSync(logDir, { recursive: true });
    fs.appendFileSync(
      path.join(logDir, 'hook-errors.log'),
      `[${new Date().toISOString()}] check-memory-min error: ${error.message}\n`,
      'utf8'
    );
  } catch {}
  process.exit(0); // エラー時は安全側に倒して終了を許可
}
