/**
 * 100% offline OOXML PowerPoint (.pptx) generator following Statusljus v0.9.10 (ARK-005, BES-002, BES-024, BES-030, TK-009).
 * Uses zero-dependency CRC32 store-mode ZIP, 16:9 widescreen slides, embedded scalable SVG diagrams,
 * and native editable DrawingML tables paginated across multiple slides.
 */

import { exportGantt, exportWheel, wheelPeriodLabel, ganttPeriodLabel } from "./index.js";
import { layout } from "../vyer/layout.js";

const SLIDE_W = 12192000; // 13.333 in (16:9 widescreen, matching Statusljus v0.9.10)
const SLIDE_H = 6858000;  // 7.5 in
const MARGIN_X = 457200;  // 0.5 in
const HEADER_H = 780000;
const CONTENT_W = SLIDE_W - MARGIN_X * 2;
const CONTENT_H = SLIDE_H - HEADER_H - 360000;

// Valid 68-byte 1x1 transparent RGBA PNG fallback for OOXML svgBlip compatibility.
const FALLBACK_PNG = new Uint8Array([
  137, 80, 78, 71, 13, 10, 26, 10, 0, 0, 0, 13, 73, 72, 68, 82,
  0, 0, 0, 1, 0, 0, 0, 1, 8, 6, 0, 0, 0, 31, 21, 196, 137,
  0, 0, 0, 11, 73, 68, 65, 84, 120, 156, 99, 96, 0, 2, 0, 0, 5, 0, 1, 122, 94, 171, 63,
  0, 0, 0, 0, 73, 69, 78, 68, 174, 66, 96, 130,
]);

const CRC32_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let i = 0; i < 256; i += 1) {
    let c = i;
    for (let k = 0; k < 8; k += 1) {
      c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
    }
    table[i] = c >>> 0;
  }
  return table;
})();

export function crc32(bytes) {
  let crc = 0xFFFFFFFF;
  for (let i = 0; i < bytes.length; i += 1) {
    crc = CRC32_TABLE[(crc ^ bytes[i]) & 0xFF] ^ (crc >>> 8);
  }
  return (crc ^ 0xFFFFFFFF) >>> 0;
}

function utf8Encode(str) {
  return new TextEncoder().encode(str);
}

export function buildZipBytes(entries) {
  const localParts = [];
  const centralParts = [];
  let offset = 0;

  for (let i = 0; i < entries.length; i += 1) {
    const nameBytes = utf8Encode(entries[i].name);
    const dataBytes = typeof entries[i].content === "string"
      ? utf8Encode(entries[i].content)
      : entries[i].content;
    const checksum = crc32(dataBytes);
    const size = dataBytes.length;

    const localHeader = new ArrayBuffer(30 + nameBytes.length);
    const lv = new DataView(localHeader);
    lv.setUint32(0, 0x04034B50, true);
    lv.setUint16(4, 20, true);
    lv.setUint16(6, 0x0800, true);
    lv.setUint16(8, 0, true);
    lv.setUint16(10, 0, true);
    lv.setUint16(12, 0x5921, true);
    lv.setUint32(14, checksum, true);
    lv.setUint32(18, size, true);
    lv.setUint32(22, size, true);
    lv.setUint16(26, nameBytes.length, true);
    lv.setUint16(28, 0, true);
    new Uint8Array(localHeader, 30).set(nameBytes);

    localParts.push(new Uint8Array(localHeader), dataBytes);

    const centralHeader = new ArrayBuffer(46 + nameBytes.length);
    const cv = new DataView(centralHeader);
    cv.setUint32(0, 0x02014B50, true);
    cv.setUint16(4, 20, true);
    cv.setUint16(6, 20, true);
    cv.setUint16(8, 0x0800, true);
    cv.setUint16(10, 0, true);
    cv.setUint16(12, 0, true);
    cv.setUint16(14, 0x5921, true);
    cv.setUint32(16, checksum, true);
    cv.setUint32(20, size, true);
    cv.setUint32(24, size, true);
    cv.setUint16(28, nameBytes.length, true);
    cv.setUint16(30, 0, true);
    cv.setUint16(32, 0, true);
    cv.setUint16(34, 0, true);
    cv.setUint16(36, 0, true);
    cv.setUint32(38, 0, true);
    cv.setUint32(42, offset, true);
    new Uint8Array(centralHeader, 46).set(nameBytes);

    centralParts.push(new Uint8Array(centralHeader));
    offset += 30 + nameBytes.length + size;
  }

  let centralSize = 0;
  for (const part of centralParts) centralSize += part.length;

  const endRecord = new ArrayBuffer(22);
  const ev = new DataView(endRecord);
  ev.setUint32(0, 0x06054B50, true);
  ev.setUint16(4, 0, true);
  ev.setUint16(6, 0, true);
  ev.setUint16(8, entries.length, true);
  ev.setUint16(10, entries.length, true);
  ev.setUint32(12, centralSize, true);
  ev.setUint32(16, offset, true);
  ev.setUint16(20, 0, true);

  const total = offset + centralSize + 22;
  const out = new Uint8Array(total);
  let pos = 0;
  for (const part of localParts) { out.set(part, pos); pos += part.length; }
  for (const part of centralParts) { out.set(part, pos); pos += part.length; }
  out.set(new Uint8Array(endRecord), pos);
  return out;
}

function escapeXml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

function hexColor(color, fallback) {
  const m = String(color || "").trim().match(/^#?([0-9a-fA-F]{6})$/);
  return m ? m[1].toUpperCase() : fallback;
}

function primaryFontName(fontStack) {
  const first = String(fontStack || "Segoe UI").split(",")[0].replace(/["']/g, "").trim();
  return first || "Segoe UI";
}

function parseSvgDimensions(svgText) {
  const vb = String(svgText).match(/viewBox="([^"]+)"/);
  if (vb) {
    const parts = vb[1].trim().split(/\s+/).map(Number);
    if (parts.length === 4 && parts[2] > 0 && parts[3] > 0) {
      return { width: parts[2], height: parts[3] };
    }
  }
  const wm = String(svgText).match(/\bwidth="([0-9.]+)"/);
  const hm = String(svgText).match(/\bheight="([0-9.]+)"/);
  return {
    width: wm ? Math.max(1, Number(wm[1])) : 1200,
    height: hm ? Math.max(1, Number(hm[1])) : 700,
  };
}

function fitRect(srcW, srcH, boxX, boxY, boxW, boxH) {
  const scale = Math.min(boxW / srcW, boxH / srcH);
  const w = Math.round(srcW * scale);
  const h = Math.round(srcH * scale);
  return {
    x: Math.round(boxX + (boxW - w) / 2),
    y: Math.round(boxY + (boxH - h) / 2),
    cx: w,
    cy: h,
  };
}

function buildTitleShape(id, heading, subtitle, style, font) {
  const ink = hexColor(style.ink, "EEF1FA");
  const muted = hexColor(style.muted, "9FA9BD");
  return (
    '<p:sp>' +
      `<p:nvSpPr><p:cNvPr id="${id}" name="Rubrik"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>` +
      '<p:spPr>' +
        `<a:xfrm><a:off x="${MARGIN_X}" y="180000"/><a:ext cx="${CONTENT_W}" cy="560000"/></a:xfrm>` +
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/>' +
      '</p:spPr>' +
      '<p:txBody>' +
        '<a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0"/>' +
        '<a:lstStyle/>' +
        '<a:p><a:r>' +
          `<a:rPr lang="sv-SE" sz="2000" b="1"><a:solidFill><a:srgbClr val="${ink}"/></a:solidFill><a:latin typeface="${escapeXml(font)}"/></a:rPr>` +
          `<a:t>${escapeXml(heading)}</a:t>` +
        '</a:r></a:p>' +
        (subtitle
          ? '<a:p><a:r>' +
              `<a:rPr lang="sv-SE" sz="1200"><a:solidFill><a:srgbClr val="${muted}"/></a:solidFill><a:latin typeface="${escapeXml(font)}"/></a:rPr>` +
              `<a:t>${escapeXml(subtitle)}</a:t>` +
            '</a:r></a:p>'
          : "") +
      '</p:txBody>' +
    '</p:sp>'
  );
}

function buildSvgPicture(id, name, rect, pngRelId, svgRelId) {
  return (
    '<p:pic>' +
      `<p:nvPicPr><p:cNvPr id="${id}" name="${escapeXml(name)}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>` +
      '<p:blipFill>' +
        `<a:blip r:embed="${pngRelId}">` +
          '<a:extLst>' +
            '<a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">' +
              `<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="${svgRelId}"/>` +
            '</a:ext>' +
          '</a:extLst>' +
        '</a:blip>' +
        '<a:stretch><a:fillRect/></a:stretch>' +
      '</p:blipFill>' +
      '<p:spPr>' +
        `<a:xfrm><a:off x="${rect.x}" y="${rect.y}"/><a:ext cx="${rect.cx}" cy="${rect.cy}"/></a:xfrm>` +
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>' +
      '</p:spPr>' +
    '</p:pic>'
  );
}

function buildTableFrame(id, headings, rows, style, font, preview) {
  const ink = hexColor(style.ink, "EEF1FA");
  const bg = hexColor(style.bg, "12161F");
  const band = hexColor(style.band, "1A2130");
  const grid = hexColor(style.grid, "30394D");
  const colWeights = [0.05, 0.28, 0.12, 0.12, 0.17, 0.18, 0.08];
  const colWidths = colWeights.map(w => Math.round(CONTENT_W * w));
  const rowH = 360000;
  const totalH = Math.min(CONTENT_H, (rows.length + 1) * rowH);

  preview?.({headings,rows,colWidths,rect:{x:MARGIN_X,y:HEADER_H,cx:CONTENT_W,cy:totalH}});

  function cellXml(text, fillHex, bold) {
    const textInk = fillHex === band ? hexColor(style.bandInk, ink) : ink;
    const border = side => `<a:${side} w="6350"><a:solidFill><a:srgbClr val="${grid}"/></a:solidFill></a:${side}>`;
    return (
      '<a:tc>' +
        '<a:txBody>' +
          '<a:bodyPr lIns="60000" rIns="60000" tIns="30000" bIns="30000" anchor="ctr"/>' +
          '<a:lstStyle/>' +
          '<a:p><a:r>' +
            `<a:rPr lang="sv-SE" sz="1050"${bold ? ' b="1"' : ""}><a:solidFill><a:srgbClr val="${textInk}"/></a:solidFill><a:latin typeface="${escapeXml(font)}"/></a:rPr>` +
            `<a:t>${escapeXml(text)}</a:t>` +
          '</a:r></a:p>' +
        '</a:txBody>' +
        `<a:tcPr>${border("lnL")}${border("lnR")}${border("lnT")}${border("lnB")}` +
          `<a:solidFill><a:srgbClr val="${fillHex}"/></a:solidFill></a:tcPr>` +
      '</a:tc>'
    );
  }

  const headerRow = `<a:tr h="${rowH}">${headings.map(h => cellXml(h, band, true)).join("")}</a:tr>`;
  const bodyRows = rows.map((cells, idx) =>
    `<a:tr h="${rowH}">${cells.map(c => cellXml(c, idx % 2 === 0 ? bg : band, false)).join("")}</a:tr>`
  ).join("");

  return (
    '<p:graphicFrame>' +
      `<p:nvGraphicFramePr><p:cNvPr id="${id}" name="Aktivitetstabell"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>` +
      `<p:xfrm><a:off x="${MARGIN_X}" y="${HEADER_H}"/><a:ext cx="${CONTENT_W}" cy="${totalH}"/></p:xfrm>` +
      '<a:graphic>' +
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">' +
          '<a:tbl>' +
            '<a:tblPr firstRow="1" bandRow="1"/>' +
            `<a:tblGrid>${colWidths.map(w => `<a:gridCol w="${w}"/>`).join("")}</a:tblGrid>` +
            headerRow +
            bodyRows +
          '</a:tbl>' +
        '</a:graphicData>' +
      '</a:graphic>' +
    '</p:graphicFrame>'
  );
}

function wrapSlideXml(shapesXml, style) {
  const bg = hexColor(style.bg, "12161F");
  return (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" ' +
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ' +
           'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">' +
      '<p:cSld>' +
        `<p:bg><p:bgPr><a:solidFill><a:srgbClr val="${bg}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>` +
        '<p:spTree>' +
          '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>' +
          '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>' +
          shapesXml +
        '</p:spTree>' +
      '</p:cSld>' +
      '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>' +
    '</p:sld>'
  );
}

function listNames(list, ids) {
  return (list || []).filter(item => (ids || []).includes(item.id)).map(item => item.name).join(", ");
}

export function buildPptxEntries(plan, view, style, options = {}) {
  const includeWheel = options.includeWheel !== false;
  const includeGantt = options.includeGantt !== false;
  const includeTable = options.includeTable !== false;
  const lines = options.lines ?? Boolean(view.lines);
  const actorWarnings = options.actorWarnings ?? Boolean(view.actorWarnings);
  const rowsPerSlide = Math.max(1, Number(options.rowsPerSlide) || 12);

  const font = primaryFontName(style.font);
  const planTitle = plan.meta?.title || "Min plan";
  const slides = [];
  const media = [];

  function preview(heading, subtitle, content) {
    options.preview?.({heading,subtitle,width:SLIDE_W,height:SLIDE_H,margin:MARGIN_X,...content});
  }

  function addDiagramSlide(heading, subtitle, svgText, baseName) {
    const dims = parseSvgDimensions(svgText);
    const rect = fitRect(dims.width, dims.height, MARGIN_X, HEADER_H, CONTENT_W, CONTENT_H);
    preview(heading,subtitle,{svgText,rect});
    const svgFile = `${baseName}.svg`;
    const pngFile = `${baseName}.png`;
    media.push({ name: `ppt/media/${svgFile}`, content: svgText });
    media.push({ name: `ppt/media/${pngFile}`, content: FALLBACK_PNG });
    const shapes =
      buildTitleShape(2, heading, subtitle, style, font) +
      buildSvgPicture(3, heading, rect, "rId2", "rId3");
    slides.push({
      xml: wrapSlideXml(shapes, style),
      rels: [
        { id: "rId2", type: "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image", target: `../media/${pngFile}` },
        { id: "rId3", type: "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image", target: `../media/${svgFile}` },
      ],
    });
  }

  if (includeWheel) {
    const wheelView = { ...view, actorWarnings, mode: "Årshjul" };
    const wheelSvg = exportWheel(plan, wheelView, style, lines);
    const periodText = wheelPeriodLabel(wheelView);
    addDiagramSlide(
      `${planTitle} · Årshjul`,
      `${periodText}${wheelView.byActor ? " · Aktörsspår" : ""}`,
      wheelSvg,
      "wheel"
    );
  }

  if (includeGantt) {
    const ganttView = { ...view, actorWarnings, mode: "Gantt" };
    const ganttSvg = exportGantt(plan, ganttView, style, lines);
    const { period } = layout(plan, ganttView);
    addDiagramSlide(
      `${planTitle} · Gantt`,
      ganttPeriodLabel(ganttView, period),
      ganttSvg,
      "gantt"
    );
  }

  if (includeTable) {
    const headings = ["Nr", "Aktivitet", "Start", "Slut", "Spår", "Aktörer", "Del av"];
    const numbers = new Map(plan.activities.map((a, i) => [a.id, i + 1]));
    const allRows = plan.activities.map(a => [
      String(numbers.get(a.id)),
      a.title,
      a.startDate,
      a.endDate,
      listNames(plan.tracks, a.trackIds),
      listNames(plan.actors, a.actorIds),
      a.parentId ? String(numbers.get(a.parentId)) : "",
    ]);
    const chunks = [];
    for (let i = 0; i < allRows.length; i += rowsPerSlide) {
      chunks.push(allRows.slice(i, i + rowsPerSlide));
    }
    if (!chunks.length) chunks.push([["", "Inga aktiviteter", "", "", "", "", ""]]);
    chunks.forEach((chunk, idx) => {
      const sub = chunks.length > 1
        ? `Hela planen · ${allRows.length} aktiviteter (sida ${idx + 1} av ${chunks.length})`
        : `Hela planen · ${allRows.length} aktiviteter`;
      const shapes =
        buildTitleShape(2, `${planTitle} · Aktivitetstabell`, sub, style, font) +
        buildTableFrame(3, headings, chunk, style, font,
          table=>preview(planTitle+" · Aktivitetstabell",sub,table));
      slides.push({ xml: wrapSlideXml(shapes, style), rels: [] });
    });
  }

  if (!slides.length) {
    throw new Error("Välj minst ett innehåll att exportera till PowerPoint.");
  }

  const nowIso = "2026-12-23T00:00:00Z";
  const hasSvg = media.some(m => m.name.endsWith(".svg"));
  const hasPng = media.some(m => m.name.endsWith(".png"));

  const contentTypesXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>' +
      '<Default Extension="xml" ContentType="application/xml"/>' +
      (hasPng ? '<Default Extension="png" ContentType="image/png"/>' : "") +
      (hasSvg ? '<Default Extension="svg" ContentType="image/svg+xml"/>' : "") +
      '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>' +
      slides.map((_, i) => `<Override PartName="/ppt/slides/slide${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>`).join("") +
      '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>' +
      '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>' +
      '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>' +
      '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>' +
      '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>' +
    '</Types>';

  const rootRelsXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>' +
      '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>' +
      '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>' +
    '</Relationships>';

  const coreXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" ' +
                       'xmlns:dc="http://purl.org/dc/elements/1.1/" ' +
                       'xmlns:dcterms="http://purl.org/dc/terms/" ' +
                       'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">' +
      `<dc:title>${escapeXml(planTitle)}</dc:title>` +
      '<dc:creator>HyperActivityDisc</dc:creator>' +
      `<dcterms:created xsi:type="dcterms:W3CDTF">${nowIso}</dcterms:created>` +
      `<dcterms:modified xsi:type="dcterms:W3CDTF">${nowIso}</dcterms:modified>` +
    '</cp:coreProperties>';

  const appXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">' +
      '<Application>HyperActivityDisc</Application>' +
      `<Slides>${slides.length}</Slides>` +
      '<PresentationFormat>Widescreen</PresentationFormat>' +
    '</Properties>';

  const presentationXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" ' +
                    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ' +
                    'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">' +
      '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>' +
      `<p:sldIdLst>${slides.map((_, i) => `<p:sldId id="${256 + i}" r:id="rId${i + 2}"/>`).join("")}</p:sldIdLst>` +
      `<p:sldSz cx="${SLIDE_W}" cy="${SLIDE_H}"/>` +
      '<p:notesSz cx="6858000" cy="9144000"/>' +
    '</p:presentation>';

  const presentationRelsXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>' +
      slides.map((_, i) => `<Relationship Id="rId${i + 2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide${i + 1}.xml"/>`).join("") +
    '</Relationships>';

  const slideLayoutXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" ' +
                 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ' +
                 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">' +
      '<p:cSld name="Tom"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>' +
      '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>' +
      '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>' +
    '</p:sldLayout>';

  const slideLayoutRelsXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>' +
    '</Relationships>';

  const slideMasterXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" ' +
                 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ' +
                 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">' +
      '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>' +
      '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>' +
      '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>' +
      '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>' +
    '</p:sldMaster>';

  const slideMasterRelsXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>' +
      '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>' +
    '</Relationships>';

  const themeXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="HyperActivityDisc Tema">' +
      '<a:themeElements>' +
        '<a:clrScheme name="HyperActivityDisc">' +
          '<a:dk1><a:srgbClr val="0B0D11"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>' +
          '<a:dk2><a:srgbClr val="131720"/></a:dk2><a:lt2><a:srgbClr val="F1F4F9"/></a:lt2>' +
          '<a:accent1><a:srgbClr val="AC9AFF"/></a:accent1><a:accent2><a:srgbClr val="5BDABB"/></a:accent2>' +
          '<a:accent3><a:srgbClr val="FFA47C"/></a:accent3><a:accent4><a:srgbClr val="8CCAFF"/></a:accent4>' +
          '<a:accent5><a:srgbClr val="FF91C1"/></a:accent5><a:accent6><a:srgbClr val="FFC969"/></a:accent6>' +
          '<a:hlink><a:srgbClr val="8CCAFF"/></a:hlink><a:folHlink><a:srgbClr val="9FA9BD"/></a:folHlink>' +
        '</a:clrScheme>' +
        '<a:fontScheme name="HyperActivityDisc Fonter">' +
          `<a:majorFont><a:latin typeface="${escapeXml(font)}"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>` +
          `<a:minorFont><a:latin typeface="${escapeXml(font)}"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>` +
        '</a:fontScheme>' +
        '<a:fmtScheme name="HyperActivityDisc Format">' +
          '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>' +
          '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="28575"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>' +
          '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>' +
          '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>' +
        '</a:fmtScheme>' +
      '</a:themeElements>' +
    '</a:theme>';

  const entries = [
    { name: "[Content_Types].xml", content: contentTypesXml },
    { name: "_rels/.rels", content: rootRelsXml },
    { name: "docProps/core.xml", content: coreXml },
    { name: "docProps/app.xml", content: appXml },
    { name: "ppt/presentation.xml", content: presentationXml },
    { name: "ppt/_rels/presentation.xml.rels", content: presentationRelsXml },
    ...slides.flatMap((slide, i) => [
      { name: `ppt/slides/slide${i + 1}.xml`, content: slide.xml },
      {
        name: `ppt/slides/_rels/slide${i + 1}.xml.rels`,
        content:
          '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
          '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>' +
            slide.rels.map(r => `<Relationship Id="${r.id}" Type="${r.type}" Target="${r.target}"/>`).join("") +
          '</Relationships>',
      },
    ]),
    ...media,
    { name: "ppt/slideLayouts/slideLayout1.xml", content: slideLayoutXml },
    { name: "ppt/slideLayouts/_rels/slideLayout1.xml.rels", content: slideLayoutRelsXml },
    { name: "ppt/slideMasters/slideMaster1.xml", content: slideMasterXml },
    { name: "ppt/slideMasters/_rels/slideMaster1.xml.rels", content: slideMasterRelsXml },
    { name: "ppt/theme/theme1.xml", content: themeXml },
  ];

  return entries;
}

export function exportPptx(plan, view, style, options = {}) {
  return buildZipBytes(buildPptxEntries(plan, view, style, options));
}
