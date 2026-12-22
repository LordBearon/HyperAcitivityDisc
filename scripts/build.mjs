/**
 * Deterministic zero-dependency offline single-file HTML bundler (ARK-001, TK-001, BES-024).
 * Resolves local relative ESM modules from src/app/main.js and emits dist/hyperactivitydisc.html.
 */

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const DEFAULT_ROOT = path.resolve(__dirname, "..");

function toPosix(filePath) {
  return filePath.split(path.sep).join("/");
}

function normalizeNewlines(text) {
  return text.replace(/\r\n/g, "\n");
}

function resolveModuleId(fromFile, specifier, rootDir) {
  if (!specifier.startsWith("./") && !specifier.startsWith("../")) {
    throw new Error(
      `External or bare import '${specifier}' in '${path.relative(rootDir, fromFile)}' is forbidden (IFK-003/ARK-001).`
    );
  }
  const abs = path.resolve(path.dirname(fromFile), specifier);
  return abs;
}

/**
 * Transforms a single local ESM file into a CommonJS-like factory body using __req(id) and __exp.
 */
function transformModule(absPath, rootDir) {
  const raw = normalizeNewlines(readFileSync(absPath, "utf8"));
  const deps = [];
  let code = raw;

  // 1. Named imports: import { a, b as c } from './x.js';
  code = code.replace(
    /^\s*import\s*\{([\s\S]*?)\}\s*from\s*["']([^"']+)["'];?\s*$/gm,
    (_m, specList, specifier) => {
      const target = resolveModuleId(absPath, specifier, rootDir);
      deps.push(target);
      const id = toPosix(path.relative(rootDir, target));
      const bindings = specList
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean)
        .map((part) => {
          const asMatch = part.match(/^([A-Za-z0-9_$]+)\s+as\s+([A-Za-z0-9_$]+)$/);
          return asMatch ? `${asMatch[1]}: ${asMatch[2]}` : part;
        })
        .join(", ");
      return `const { ${bindings} } = __req(${JSON.stringify(id)});`;
    }
  );

  // 2. Namespace imports: import * as ns from './x.js';
  code = code.replace(
    /^\s*import\s*\*\s*as\s+([A-Za-z0-9_$]+)\s+from\s*["']([^"']+)["'];?\s*$/gm,
    (_m, nsName, specifier) => {
      const target = resolveModuleId(absPath, specifier, rootDir);
      deps.push(target);
      const id = toPosix(path.relative(rootDir, target));
      return `const ${nsName} = __req(${JSON.stringify(id)});`;
    }
  );

  // 3. Default imports: import foo from './x.js';
  code = code.replace(
    /^\s*import\s+([A-Za-z0-9_$]+)\s+from\s*["']([^"']+)["'];?\s*$/gm,
    (_m, defName, specifier) => {
      const target = resolveModuleId(absPath, specifier, rootDir);
      deps.push(target);
      const id = toPosix(path.relative(rootDir, target));
      return `const ${defName} = __req(${JSON.stringify(id)}).default;`;
    }
  );

  // 4. Side-effect imports: import './x.js';
  code = code.replace(
    /^\s*import\s+["']([^"']+)["'];?\s*$/gm,
    (_m, specifier) => {
      const target = resolveModuleId(absPath, specifier, rootDir);
      deps.push(target);
      const id = toPosix(path.relative(rootDir, target));
      return `__req(${JSON.stringify(id)});`;
    }
  );

  const exportedNames = [];

  // 5. export async function / export function / export class
  code = code.replace(
    /^(\s*)export\s+(async\s+function|function|class)\s+([A-Za-z0-9_$]+)/gm,
    (_m, indent, decl, name) => {
      exportedNames.push([name, name]);
      return `${indent}${decl} ${name}`;
    }
  );

  // 6. export const / export let / export var
  code = code.replace(
    /^(\s*)export\s+(const|let|var)\s+([A-Za-z0-9_$]+)/gm,
    (_m, indent, decl, name) => {
      exportedNames.push([name, name]);
      return `${indent}${decl} ${name}`;
    }
  );

  // 7. export default ...
  code = code.replace(/^(\s*)export\s+default\s+/gm, "$1__exp.default = ");

  // 8. export { a, b as c };
  code = code.replace(/^\s*export\s*\{([\s\S]*?)\};?\s*$/gm, (_m, list) => {
    for (const part of list.split(",").map((s) => s.trim()).filter(Boolean)) {
      const asMatch = part.match(/^([A-Za-z0-9_$]+)\s+as\s+([A-Za-z0-9_$]+)$/);
      if (asMatch) {
        exportedNames.push([asMatch[2], asMatch[1]]);
      } else {
        exportedNames.push([part, part]);
      }
    }
    return "";
  });

  if (exportedNames.length > 0) {
    const assigns = exportedNames
      .map(([expKey, localName]) => `__exp[${JSON.stringify(expKey)}] = ${localName};`)
      .join("\n");
    code = `${code.trimEnd()}\n${assigns}\n`;
  }

  return { deps, code };
}

function collectModules(entryFile, rootDir) {
  const ordered = [];
  const state = new Map(); // absPath -> 1 (visiting) | 2 (done)
  const transformed = new Map();

  function visit(absPath) {
    const st = state.get(absPath);
    if (st === 1) {
      throw new Error(`Circular module dependency detected at '${path.relative(rootDir, absPath)}'.`);
    }
    if (st === 2) {
      return;
    }
    state.set(absPath, 1);
    const mod = transformModule(absPath, rootDir);
    transformed.set(absPath, mod.code);
    const uniqueDeps = [...new Set(mod.deps)].sort((a, b) =>
      toPosix(path.relative(rootDir, a)).localeCompare(toPosix(path.relative(rootDir, b)))
    );
    for (const dep of uniqueDeps) {
      visit(dep);
    }
    state.set(absPath, 2);
    ordered.push(absPath);
  }

  visit(entryFile);
  return { ordered, transformed };
}

export function buildBundle({
  rootDir = DEFAULT_ROOT,
  entryRel = "src/app/main.js",
  templateRel = "src/app/index.html",
  styleRel = "src/app/styles.css",
  outRel = "dist/hyperactivitydisc.html",
} = {}) {
  const entryAbs = path.resolve(rootDir, entryRel);
  const templateAbs = path.resolve(rootDir, templateRel);
  const styleAbs = path.resolve(rootDir, styleRel);
  const outAbs = path.resolve(rootDir, outRel);

  const template = normalizeNewlines(readFileSync(templateAbs, "utf8"));
  const styles = normalizeNewlines(readFileSync(styleAbs, "utf8")).trim();
  const { ordered, transformed } = collectModules(entryAbs, rootDir);

  const registryEntries = ordered
    .map((absPath) => {
      const id = toPosix(path.relative(rootDir, absPath));
      const body = transformed.get(absPath).trimEnd();
      return `  ${JSON.stringify(id)}: function (__req, __exp) {\n${body}\n  }`;
    })
    .join(",\n");

  const entryId = toPosix(path.relative(rootDir, entryAbs));
  const bundleJs = [
    "(function () {",
    '  "use strict";',
    "  const __modules = {",
    registryEntries,
    "  };",
    "  const __cache = Object.create(null);",
    "  function __req(id) {",
    "    if (__cache[id]) return __cache[id];",
    "    if (!Object.prototype.hasOwnProperty.call(__modules, id)) {",
    '      throw new Error("Unknown module: " + id);',
    "    }",
    "    const exports = {};",
    "    __cache[id] = exports;",
    "    __modules[id](__req, exports);",
    "    return exports;",
    "  }",
    `  __req(${JSON.stringify(entryId)});`,
    "})();",
  ]
    .join("\n")
    .replace(/<\/script/gi, "<\\/script");

  const html = template
    .replace("/* INLINE_STYLE */", styles)
    .replace("/* INLINE_SCRIPT */", bundleJs);

  mkdirSync(path.dirname(outAbs), { recursive: true });
  writeFileSync(outAbs, html, "utf8");
  return { outAbs, html, moduleCount: ordered.length };
}

if (process.argv[1] && path.resolve(process.argv[1]) === __filename) {
  const { outAbs, moduleCount } = buildBundle();
  const rel = toPosix(path.relative(DEFAULT_ROOT, outAbs));
  console.log(`OK: Built ${rel} (${moduleCount} modules, offline deterministic bundle).`);
}
