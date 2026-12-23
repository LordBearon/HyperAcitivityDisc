/**
 * Zero-dependency syntax, architecture-boundary, and offline-hygiene linter (ARK-001, IFK-003).
 */

import { existsSync, readdirSync, readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, "..");

const ALLOWED_XML_NS = [
  "http://www.w3.org/2000/svg",
  "http://www.w3.org/1999/xlink",
  "http://www.w3.org/2001/XMLSchema-instance",
  "http://schemas.openxmlformats.org/",
  "http://schemas.microsoft.com/office/drawing/2016/SVG/main",
  "http://purl.org/dc/elements/1.1/",
  "http://purl.org/dc/terms/",
];

function walkJsFiles(dir) {
  if (!existsSync(dir)) return [];
  const results = [];
  for (const entry of readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results.push(...walkJsFiles(full));
    } else if (entry.isFile() && (entry.name.endsWith(".js") || entry.name.endsWith(".mjs"))) {
      results.push(full);
    }
  }
  return results;
}

function stripAllowedNamespaces(text) {
  let out = text;
  for (const ns of ALLOWED_XML_NS) {
    out = out.split(ns).join("");
  }
  return out;
}

const errors = [];
const jsFiles = [
  ...walkJsFiles(path.join(ROOT, "src")),
  ...walkJsFiles(path.join(ROOT, "scripts")),
  ...walkJsFiles(path.join(ROOT, "tests", "js")),
];

for (const file of jsFiles) {
  const rel = path.relative(ROOT, file).split(path.sep).join("/");

  // 1. Native Node syntax validation
  const check = spawnSync(process.execPath, ["--check", file], { encoding: "utf8" });
  if (check.status !== 0) {
    errors.push(`${rel}: syntax error:\n${check.stderr.trim()}`);
  }

  const content = readFileSync(file, "utf8");

  // 2. Forbid spikes/ imports anywhere in production code (Agentkontrakt §2)
  if (rel.startsWith("src/") && /['"](?:\.\.?\/)*spikes\//.test(content)) {
    errors.push(`${rel}: forbidden import from spikes/ in production code.`);
  }

  // 3. Enforce pure domain boundary under src/plan/ (references/code-architecture.md)
  if (rel.startsWith("src/plan/")) {
    const forbiddenDom = /\b(window|document|localStorage|sessionStorage|XMLHttpRequest)\b/;
    const match = content.match(forbiddenDom);
    if (match) {
      errors.push(`${rel}: pure domain module must not reference '${match[1]}'.`);
    }
  }

  // 4. Enforce 100% offline constraint under src/ (IFK-003, BES-024)
  if (rel.startsWith("src/")) {
    const scrubbed = stripAllowedNamespaces(content);
    if (/\b(fetch|XMLHttpRequest|WebSocket)\s*\(/.test(scrubbed) || /\bnavigator\.sendBeacon\b/.test(scrubbed)) {
      errors.push(`${rel}: network API usage is forbidden (IFK-003).`);
    }
    if (/https?:\/\/|\/\/cdn\./i.test(scrubbed)) {
      errors.push(`${rel}: external URL reference is forbidden in src/ (IFK-003).`);
    }
  }
}

// 5. If built artifact exists, verify zero external references in dist/hyperactivitydisc.html
const distHtml = path.join(ROOT, "dist", "hyperactivitydisc.html");
if (existsSync(distHtml)) {
  const html = stripAllowedNamespaces(readFileSync(distHtml, "utf8"));
  if (/<script[^>]+src=/i.test(html)) {
    errors.push("dist/hyperactivitydisc.html: external <script src=...> is forbidden (IFK-001/IFK-003).");
  }
  if (/<link[^>]+href=/i.test(html)) {
    errors.push("dist/hyperactivitydisc.html: external <link href=...> is forbidden (IFK-001/IFK-003).");
  }
  if (/https?:\/\//i.test(html)) {
    errors.push("dist/hyperactivitydisc.html: external http(s) URL is forbidden (IFK-003).");
  }
}

if (errors.length > 0) {
  console.error("LINT FAILED:\n" + errors.map((e) => `- ${e}`).join("\n"));
  process.exit(1);
}

console.log(`OK: Lint passed (${jsFiles.length} JS/MJS files checked).`);
