#!/usr/bin/env node

const fs = require("fs");
const path = require("path");

const ROOT = process.cwd();
const MEMORY_PATH = path.join(ROOT, "memory.md");
const SECTIONS = ["Project", "Rules", "Commands", "Pitfalls", "Preferences", "Open"];
const LIMITS = { Project: 5, Rules: 10, Commands: 10, Pitfalls: 10, Preferences: 10, Open: 5 };
const MAX_SESSION_ITEMS = 3;
const MAX_TOTAL_LINES = 100;

const forbiddenPatterns = [
  /API[_-]?KEY/i,
  /TOKEN/i,
  /PASSWORD/i,
  /SECRET/i,
  /PRIVATE_KEY/i,
  /BEGIN PRIVATE KEY/i,
  /\bBearer\b/i,
  /\.env\b/i,
  /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i,
  /(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4}/,
  /個人情報|顧客名|契約情報/,
];

function readInput() {
  const inputIndex = process.argv.indexOf("--input");
  const raw = inputIndex >= 0
    ? fs.readFileSync(path.resolve(ROOT, process.argv[inputIndex + 1]), "utf8")
    : fs.readFileSync(0, "utf8");
  if (!raw.trim()) return { memoryCandidates: [] };
  return JSON.parse(raw.replace(/^\uFEFF/, ""));
}

function skeleton() {
  return `# memory.md

## Project
- 

## Rules
- 

## Commands
- 

## Pitfalls
- 

## Preferences
- 

## Open
- 
`;
}

function readMemory() {
  if (!fs.existsSync(MEMORY_PATH)) return skeleton();
  return fs.readFileSync(MEMORY_PATH, "utf8").replace(/\r\n/g, "\n");
}

function hasForbidden(text) {
  return forbiddenPatterns.some((pattern) => pattern.test(text));
}

function normalize(text) {
  return String(text || "")
    .replace(/^\s*-\s*/, "")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
}

function cleanContent(text) {
  return String(text || "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 120);
}

function parseMemory(content) {
  const result = Object.fromEntries(SECTIONS.map((section) => [section, []]));
  let current = null;
  for (const line of content.split("\n")) {
    const heading = line.match(/^##\s+(.+?)\s*$/);
    if (heading) {
      current = SECTIONS.includes(heading[1]) ? heading[1] : null;
      continue;
    }
    if (current && line.trim().startsWith("- ")) {
      const item = line.replace(/^\s*-\s*/, "").trim();
      if (item) result[current].push(item);
    }
  }
  return result;
}

function isValuable(candidate, existingNorms) {
  const section = SECTIONS.includes(candidate.section) ? candidate.section : null;
  const content = cleanContent(candidate.content);
  if (!section || !content) return false;
  if (content.length > 120) return false;
  if (/[�]/.test(content) || /\?{4,}/.test(content)) return false;
  if (hasForbidden(`${section} ${content} ${candidate.reason || ""}`)) return false;
  if (existingNorms.has(normalize(content))) return false;
  return true;
}

function renderMemory(data) {
  const lines = ["# memory.md", ""];
  for (const section of SECTIONS) {
    lines.push(`## ${section}`);
    const items = data[section].slice(0, LIMITS[section]);
    if (items.length) {
      for (const item of items) lines.push(`- ${item}`);
    } else {
      lines.push("- ");
    }
    lines.push("");
  }
  let rendered = lines.join("\n").trimEnd() + "\n";
  while (rendered.split("\n").length > MAX_TOTAL_LINES) {
    const removable = [...SECTIONS].reverse().find((section) => data[section].length > 1);
    if (!removable) break;
    data[removable].pop();
    rendered = renderMemory(data);
  }
  return rendered;
}

function backupMemory() {
  if (!fs.existsSync(MEMORY_PATH)) return;
  fs.copyFileSync(MEMORY_PATH, path.join(ROOT, "memory.md.bak"));
}

function main() {
  const input = readInput();
  const original = readMemory();
  const data = parseMemory(original);
  const existingNorms = new Set();
  for (const section of SECTIONS) {
    data[section] = data[section].filter((item) => item.trim());
    for (const item of data[section]) existingNorms.add(normalize(item));
  }

  const rawCandidates = Array.isArray(input.memoryCandidates) ? input.memoryCandidates : [];
  const accepted = [];
  let rejectedCount = 0;

  for (const candidate of rawCandidates) {
    if (accepted.length >= MAX_SESSION_ITEMS) {
      rejectedCount += 1;
      continue;
    }
    const normalizedCandidate = {
      section: candidate.section || candidate.category,
      content: cleanContent(candidate.content),
      reason: candidate.reason || "",
    };
    if (!isValuable(normalizedCandidate, existingNorms)) {
      rejectedCount += 1;
      continue;
    }
    data[normalizedCandidate.section].push(normalizedCandidate.content);
    data[normalizedCandidate.section] = data[normalizedCandidate.section].slice(0, LIMITS[normalizedCandidate.section]);
    existingNorms.add(normalize(normalizedCandidate.content));
    accepted.push(normalizedCandidate);
  }

  const next = renderMemory(data);
  if (next !== original) {
    backupMemory();
    fs.writeFileSync(MEMORY_PATH, next, "utf8");
  }

  console.log(JSON.stringify({
    ok: true,
    changed: next !== original,
    updated: accepted.map((item) => `${item.section}: ${item.content}`),
    rejectedCount,
    lineCount: next.split("\n").length,
  }, null, 2));
}

try {
  main();
} catch (error) {
  console.error(`update-memory-min failed: ${error.message}`);
  process.exitCode = 1;
}
