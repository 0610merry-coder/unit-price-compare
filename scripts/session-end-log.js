#!/usr/bin/env node
'use strict';

const fs   = require('fs');
const path = require('path');

// stdin から hookデータを読む
let hookData = {};
try {
  const raw = fs.readFileSync(0, 'utf8').trim();
  if (raw) hookData = JSON.parse(raw);
} catch {}

const cwd       = hookData.cwd || process.cwd();
const event     = hookData.hook_event_name || 'Unknown';
const sessionId = hookData.session_id || 'unknown';
const now       = new Date().toISOString().replace('T', ' ').slice(0, 19);

const logDir  = path.join(cwd, '.claude', 'hook-logs');
const logFile = path.join(logDir, 'session-events.log');

try {
  if (!fs.existsSync(logDir)) fs.mkdirSync(logDir, { recursive: true });
  fs.appendFileSync(logFile, `[${now}] ${event} | session=${sessionId}\n`, 'utf8');
} catch {}

process.exit(0);
