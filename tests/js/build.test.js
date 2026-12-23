import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

import { buildBundle } from "../../scripts/build.mjs";
import { createEmptyPlanShell, PLAN_DOMAIN_VERSION } from "../../src/plan/index.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, "..", "..");

function sha256(text) {
  return createHash("sha256").update(text, "utf8").digest("hex");
}

test("buildBundle produces deterministic byte-identical offline HTML", () => {
  const first = buildBundle({ rootDir: ROOT });
  const second = buildBundle({ rootDir: ROOT });

  assert.equal(first.moduleCount, 17);
  assert.equal(sha256(first.html), sha256(second.html));
  assert.equal(readFileSync(first.outAbs, "utf8"), second.html);
});

test("built HTML has strict offline CSP and zero external network dependencies", () => {
  const { html } = buildBundle({ rootDir: ROOT });

  assert.match(html, /Content-Security-Policy/i);
  assert.match(html, /default-src 'none'/i);
  assert.doesNotMatch(html, /<script[^>]+src=/i);
  assert.doesNotMatch(html, /<link[^>]+href=/i);
  const xmlNamespaces = [
    "http://www.w3.org/2000/svg",
    "http://www.w3.org/2001/XMLSchema-instance",
    "http://schemas.openxmlformats.org/drawingml/2006/main",
    "http://schemas.openxmlformats.org/drawingml/2006/table",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties",
    "http://schemas.openxmlformats.org/presentationml/2006/main",
    "http://schemas.openxmlformats.org/package/2006/content-types",
    "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties",
    "http://schemas.openxmlformats.org/package/2006/relationships",
    "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "http://schemas.microsoft.com/office/drawing/2016/SVG/main",
    "http://purl.org/dc/elements/1.1/",
    "http://purl.org/dc/terms/",
  ];
  let scrubbed = html;
  for (const ns of xmlNamespaces) scrubbed = scrubbed.replaceAll(ns, "");
  assert.doesNotMatch(scrubbed, /https?:\/\//i);
});

test("bundled inline script executes cleanly in dark mode with local auto-save off", () => {
  const { html } = buildBundle({ rootDir: ROOT });
  const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
  assert.ok(scriptMatch, "Expected inline <script> block in built HTML");

  const attrs = new Map();
  const rootEl = {
    textContent: "",
    setAttribute(k, v) {
      attrs.set(k, v);
    },
    getAttribute(k) {
      return attrs.get(k);
    },
  };

  const sandbox = {
    document: {
      getElementById(id) {
        return id === "app" ? rootEl : null;
      },
    },
  };

  vm.runInNewContext(scriptMatch[1], sandbox);

  assert.equal(attrs.get("data-theme"), "dark");
  assert.equal(attrs.get("data-app"), "hyperactivitydisc");
  assert.match(rootEl.textContent, /lokal lagring: av/);
});

test("src/plan runs as a pure domain module without browser globals", () => {
  const plan = createEmptyPlanShell();
  assert.equal(plan.schemaVersion, PLAN_DOMAIN_VERSION);
  assert.deepEqual(plan.tracks, []);
  assert.deepEqual(plan.activities, []);
  assert.deepEqual(plan.dependencies, []);
});

import { validatePlanDocument, createEmptyPlan } from "../../src/plan/schema.js";
test("bootstrap and application start with the same valid plan", () => {
  assert.deepEqual(createEmptyPlanShell(), createEmptyPlan());
  assert.equal(validatePlanDocument(createEmptyPlanShell()).ok, true);
});
