import test from "node:test";
import assert from "node:assert/strict";
import { appearance } from "../../src/vyer/index.js";
import { buildPptxEntries, crc32, exportPptx } from "../../src/export/pptx.js";

class SvgElement {
  constructor(tag) {
    this.tag = tag;
    this.attrs = {};
    this.children = [];
    this.textContent = "";
    this.classList = { add() {} };
    this.dataset = {};
    this.style = {};
  }
  get lastChild() { return this.children[this.children.length - 1]; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return this.attrs[k] ?? null; }
  removeAttribute(k) { delete this.attrs[k]; }
  append(...nodes) {
    for (const n of nodes) {
      if (typeof n === "string") this.textContent += n;
      else if (n) this.children.push(n);
    }
  }
}

function escapeXml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function serializeSvg(node) {
  const attrs = Object.entries(node.attrs).map(([k, v]) => ` ${k}="${escapeXml(v)}"`).join("");
  const inner = escapeXml(node.textContent) + node.children.map(serializeSvg).join("");
  return `<${node.tag}${attrs}>${inner}</${node.tag}>`;
}

function withFakeDom(fn) {
  const oldDoc = globalThis.document;
  const oldSer = globalThis.XMLSerializer;
  globalThis.document = {
    createElementNS: (_, tag) => new SvgElement(tag),
    createElement: () => ({ getContext: () => ({ measureText: s => ({ width: s.length * 8 }) }) }),
  };
  globalThis.XMLSerializer = class { serializeToString(node) { return serializeSvg(node); } };
  try { return fn(); }
  finally {
    if (oldDoc === undefined) delete globalThis.document; else globalThis.document = oldDoc;
    if (oldSer === undefined) delete globalThis.XMLSerializer; else globalThis.XMLSerializer = oldSer;
  }
}

function densePlan(trackCount, activityCount) {
  return {
    schemaVersion: 1,
    meta: { title: 'Årsplan <img src="https://example.invalid/probe"> & "2028"' },
    presentation: { themeMode: "dark", fontId: "system-sans", paletteId: "default" },
    tracks: Array.from({ length: trackCount }, (_, i) => ({ id: "t" + i, name: "Spår " + (i + 1) })),
    actors: [{ id: "X", name: "X" }, { id: "Y", name: "Y" }, { id: "Z", name: "Z" }],
    activities: Array.from({ length: activityCount }, (_, i) => ({
      id: "a" + i,
      title: i === 0 ? 'Start <img src="https://example.invalid/probe"> & "1"' : `Aktivitet ${i + 1}`,
      startDate: `2028-${String(1 + (i % 12)).padStart(2, "0")}-01`,
      endDate: `2028-${String(1 + (i % 12)).padStart(2, "0")}-15`,
      trackIds: ["t" + (i % trackCount)],
      actorIds: i % 3 === 0 ? ["X", "Y"] : ["X"],
      priority: "normal",
      notes: "",
      parentId: null,
    })),
    dependencies: [{ id: "d1", fromId: "a0", toId: "a1" }],
  };
}

test("TF-047/048/049/060: offline OOXML .pptx embeds scalable SVG wheel+Gantt and paginated editable full-plan table", () => {
  withFakeDom(() => {
    const style = appearance({ themeMode: "dark", fontId: "system-sans", paletteId: "default" });
    for (const tracks of [5, 10]) {
      const plan = densePlan(tracks, 50);
      const before = JSON.stringify(plan);
      const view = { year: 2028, quarter: 1, month: 0, span: "quarter", ganttQuarter: 1, today: "2028-02-01", lines: true, actorWarnings: true };
      const entries = buildPptxEntries(plan, view, style, { rowsPerSlide: 12 });
      const byName = new Map(entries.map(e => [e.name, e.content]));

      // ZIP binary starts with local file header PK\x03\x04 and ends with EOCD PK\x05\x06.
      const bytes = exportPptx(plan, view, style, { rowsPerSlide: 12 });
      assert.equal(bytes[0], 0x50);
      assert.equal(bytes[1], 0x4b);
      assert.equal(bytes[2], 0x03);
      assert.equal(bytes[3], 0x04);

      // Scalable SVG diagrams + valid binary PNG fallback chunks/CRCs embedded for both wheel and Gantt (TF-047, TF-048).
      assert.ok(byName.has("ppt/media/wheel.svg"));
      assert.ok(byName.has("ppt/media/gantt.svg"));
      for (const pngName of ["ppt/media/wheel.png", "ppt/media/gantt.png"]) {
        const png = byName.get(pngName);
        assert.ok(png instanceof Uint8Array && png.length >= 68);
        assert.deepEqual([...png.slice(0, 8)], [137, 80, 78, 71, 13, 10, 26, 10]);
        const viewBytes = new DataView(png.buffer, png.byteOffset, png.byteLength);
        let pos = 8;
        const types = [];
        while (pos < png.length) {
          const len = viewBytes.getUint32(pos, false);
          const type = String.fromCharCode(...png.slice(pos + 4, pos + 8));
          const payloadWithType = png.slice(pos + 4, pos + 8 + len);
          const expectedCrc = viewBytes.getUint32(pos + 8 + len, false);
          assert.equal(crc32(payloadWithType), expectedCrc, `${pngName} chunk ${type} CRC mismatch`);
          types.push(type);
          pos += 12 + len;
        }
        assert.equal(pos, png.length);
        assert.deepEqual(types, ["IHDR", "IDAT", "IEND"]);
      }
      assert.match(byName.get("ppt/slides/slide1.xml"), /asvg:svgBlip/);
      assert.match(byName.get("ppt/slides/slide2.xml"), /asvg:svgBlip/);

      // Editable table paginated across ceil(50/12)=5 slides (slides 3..7), ALL 50 activities present once despite Q1 view (TF-049).
      const tableSlides = [3, 4, 5, 6, 7].map(n => byName.get(`ppt/slides/slide${n}.xml`));
      assert.equal(tableSlides.every(s => s && s.includes("<a:tbl>") && s.includes("<a:tc>")), true);
      const allTableXml = tableSlides.join("\n");
      for (let i = 1; i < 50; i += 1) {
        const matches = allTableXml.match(new RegExp(`<a:t>Aktivitet ${i + 1}</a:t>`, "g")) || [];
        assert.equal(matches.length, 1, `Expected Aktivitet ${i + 1} exactly once in table`);
      }

      // Special chars escaped as text without active elements or external URLs in XML attributes (TF-060).
      assert.match(tableSlides[0], /Start &lt;img src=&quot;https:\/\/example\.invalid\/probe&quot;&gt; &amp; &quot;1&quot;/);
      assert.doesNotMatch(tableSlides[0], /<img\b/i);
      assert.equal(JSON.stringify(plan), before);
    }
  });
});

test("TF-052/067/068: shared actor wheel and independent relation/warning toggles in PowerPoint export", () => {
  withFakeDom(() => {
    const style = appearance({ themeMode: "dark", fontId: "system-sans", paletteId: "default" });
    for (const order of ["XYZ", "XZY"]) {
      const plan = {
        schemaVersion: 1,
        meta: { title: "Gemensam" },
        presentation: { themeMode: "dark", fontId: "system-sans", paletteId: "default" },
        tracks: [{ id: "t0", name: "Spår 1" }, { id: "t1", name: "Spår 2" }],
        actors: [...order].map(id => ({ id, name: id })),
        activities: [
          { id: "a0", title: "Gemensam A", startDate: "2028-05-01", endDate: "2028-05-10", trackIds: ["t0"], actorIds: ["X", "Y"], priority: "normal", notes: "", parentId: null },
          { id: "a1", title: "Efterföljare B", startDate: "2028-05-10", endDate: "2028-05-20", trackIds: ["t1"], actorIds: ["X"], priority: "normal", notes: "", parentId: null },
        ],
        dependencies: [{ id: "d1", fromId: "a0", toId: "a1" }],
      };
      for (const uiLines of [false, true]) {
        for (const exportLines of [false, true]) {
          for (const exportWarnings of [false, true]) {
            const view = { year: 2028, quarter: 0, month: 0, span: "year", today: "2028-05-01", byActor: true, lines: uiLines, actorWarnings: !exportWarnings };
            const entries = buildPptxEntries(plan, view, style, { lines: exportLines, actorWarnings: exportWarnings });
            const byName = new Map(entries.map(e => [e.name, e.content]));
            const wheelSvg = byName.get("ppt/media/wheel.svg");
            const ganttSvg = byName.get("ppt/media/gantt.svg");
            const tableSlide = byName.get("ppt/slides/slide3.xml");

            // Shared arc bridge appears only when X and Y are adjacent (XYZ), never in XZY (TF-052).
            assert.equal(wheelSvg.includes('data-shared-id="a0"'), order === "XYZ");
            // Table lists Gemensam A once with both X, Y and without Z.
            assert.equal((tableSlide.match(/<a:t>Gemensam A<\/a:t>/g) || []).length, 1);
            assert.match(tableSlide, /<a:t>X, Y<\/a:t>/);

            // Relation lines and actor warnings follow export options independently of UI view and each other (TF-067, TF-068).
            assert.equal(wheelSvg.includes("marker-end="), exportLines);
            assert.equal(ganttSvg.includes("marker-end="), exportLines);
            assert.equal(wheelSvg.includes('data-actor-warning="true"'), exportWarnings);
            assert.equal(ganttSvg.includes('data-actor-warning="true"'), exportWarnings);
            assert.equal(view.lines, uiLines);
          }
        }
      }
    }
  });
});
