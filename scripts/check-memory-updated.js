#!/usr/bin/env node
'use strict';

const fs   = require('fs');
const path = require('path');

// stdin から hookデータを読む
let hookData = {};
try {
  const raw = fs.readFileSync(0, 'utf8').trim();
  if (raw) hookData = JSON.parse(raw);
} catch { process.exit(0); }

const cwd            = hookData.cwd || process.cwd();
const transcriptPath = hookData.transcript_path || '';
const hookActive     = hookData.stop_hook_active === true;
const flagFile       = path.join(cwd, '.claude', 'memory-updated-flag');

// 無限ループ防止: stop_hook_activeがtrueなら既にプロンプト済み
if (hookActive) process.exit(0);

// フラグファイル確認: 今セッションで update-memory.js が実行済みか
if (fs.existsSync(flagFile)) {
  try {
    const flag  = JSON.parse(fs.readFileSync(flagFile, 'utf8'));
    const ageMs = Date.now() - new Date(flag.timestamp).getTime();
    if (ageMs < 2 * 60 * 60 * 1000) process.exit(0); // 2時間以内なら更新済み
  } catch {}
}

// トランスクリプトから作業の有無を検出
let hasWork          = false;
let hasUpdateMemory  = false;

if (transcriptPath && fs.existsSync(transcriptPath)) {
  try {
    const content = fs.readFileSync(transcriptPath, 'utf8');
    // ファイル編集ツールが使われたか（作業の主な証拠）
    if (/"name"\s*:\s*"(Edit|Write|NotebookEdit)"/.test(content)) hasWork = true;
    // update-memory スクリプトが実行されたか
    if (/update-memory/.test(content)) hasUpdateMemory = true;
  } catch {}
}

// 作業なし → スキップ
if (!hasWork) process.exit(0);

// update-memory 実行済み → スキップ
if (hasUpdateMemory) process.exit(0);

// 作業あり・memory未更新 → Stopをブロックしてプロンプト
const output = {
  hookSpecificOutput: {
    hookEventName: 'Stop',
    additionalContext: [
      '⚠️ memory.md が未更新です。',
      '今回のセッションでファイル編集が行われましたが、memory.mdへの記録がありません。',
      '',
      '次の手順で更新してください：',
      '1. .claude/session-summary.json を今回の作業内容で更新する',
      '2. node scripts/update-memory.js --input .claude/session-summary.json を実行する',
    ].join('\n')
  }
};

process.stdout.write(JSON.stringify(output) + '\n');
process.exit(2);
