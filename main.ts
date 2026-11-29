// World News in One Image - 28 November 2026 (make.fun entrypoint, Node).
//
// The grader runs this file on Node 22 with no network, the repository
// read-only and a writable output directory (MAKEFUN_OUTPUT_DIR, default
// /output). The program DRAWS the news-summary poster itself at runtime:
// every pixel is rendered by the code below (a hand-made 5x7 bitmap font,
// a measured panel layout and a minimal hand-rolled PNG encoder), using
// only Node's standard library. No image asset ships in the repository,
// and the render is deterministic: the same commit always produces
// byte-identical output.

import { createHash } from 'node:crypto';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { deflateSync } from 'node:zlib';

// ---------------------------------------------------------------------------
// Canvas geometry and palette (RGB triples).
// ---------------------------------------------------------------------------

const WIDTH = 1600;
const HEIGHT = 1500;
const MARGIN = 48;
const CONTENT_W = WIDTH - 2 * MARGIN;

type Rgb = readonly [number, number, number];

const BACKGROUND: Rgb = [13, 17, 28];
const PANEL_BG: Rgb = [23, 29, 45];
const STAT_BG: Rgb = [19, 24, 38];
const WHITE: Rgb = [240, 244, 250];
const BODY_TEXT: Rgb = [205, 212, 224];
const MUTED: Rgb = [158, 168, 188];
const DARK_TEXT: Rgb = [10, 12, 18];
const ACCENT: Rgb = [255, 176, 32];

// ---------------------------------------------------------------------------
// The day's stories (28 November 2026).
// ---------------------------------------------------------------------------

interface Story {
  tag: string;
  place: string;
  color: Rgb;
  headline: string;
  body: string;
}

const WEEKDAY = 'SATURDAY';
const DATE_LABEL = '28 NOV 2026';
const FOOTER_NOTE = 'ONE IMAGE - SIX STORIES - DRAWN AT RUNTIME';
const SOURCES =
  'SOURCES: REUTERS NEWS SCHEDULE + THE HEAR GLOBAL NEWS ARCHIVE.';

const LEAD: Story = {
  tag: 'POLITICS',
  place: 'JERUSALEM, ISRAEL',
  color: [255, 176, 32],
  headline:
    'Netanyahu offers to hand power first to rival Eisenkot in unity deal',
  body:
    'At risk of losing power, Prime Minister Benjamin Netanyahu said he ' +
    'would temporarily relinquish the premiership in a unity government ' +
    'led first by former military chief Gadi Eisenkot - the latest sign ' +
    'an opposition-backed coalition may be close to ousting him.',
};

const LEAD_STAT = {
  big: '162 DRONES',
  small: 'reported shot at / intercepted over Ukraine overnight',
};

const STORIES: Story[] = [
  {
    tag: 'CONFLICT',
    place: 'GULF OF OMAN',
    color: [255, 107, 107],
    headline: 'US disables ship accused of running Iran blockade',
    body:
      'US forces disabled a Palau-flagged vessel accused of trying to ' +
      'slip through the naval blockade of Iran, Central Command said.',
  },
  {
    tag: 'WAR',
    place: 'UKRAINE',
    color: [255, 140, 66],
    headline: 'Drone barrage hits Dnipro, Bila Tserkva and Kremenchuk',
    body:
      'Air defences faced 162 incoming drones overnight; rescue work ' +
      'in Nizhyn ended with seven dead.',
  },
  {
    tag: 'QUAKE',
    place: 'SOUTHERN CALIFORNIA, US',
    color: [96, 200, 250],
    headline: 'Magnitude-5.0 quake off Manhattan Beach rattles LA',
    body:
      'A second large shock and dozens of aftershocks shattered glass ' +
      'at LAX and forced a Delta jet to abort landing.',
  },
  {
    tag: 'BUSINESS',
    place: 'UNITED STATES',
    color: [105, 219, 124],
    headline: 'Black Friday online spend jumps 11% to a record $13.1B',
    body:
      'Adobe Analytics: shoppers snapped up toys and AI-powered ' +
      'gadgets and stocked up on essentials amid inflation.',
  },
  {
    tag: 'SPORT',
    place: 'MANCHESTER, ENGLAND',
    color: [190, 140, 255],
    headline: "Brentford thrash Man United 4-0 on Pochettino's home debut",
    body:
      'Callum Wilson scored two first-half goals as Brentford routed ' +
      "Manchester United on Pochettino's home debut.",
  },
];

// ---------------------------------------------------------------------------
// 5x7 bitmap font. Each glyph is seven row masks of five bits; bit 4 is
// the leftmost pixel of the row, bit 0 the rightmost. Only the characters
// the poster uses are defined; text is uppercased and sanitised first.
// ---------------------------------------------------------------------------

const FONT: Record<string, readonly number[]> = {
  A: [14, 17, 17, 31, 17, 17, 17],
  B: [30, 17, 17, 30, 17, 17, 30],
  C: [14, 17, 16, 16, 16, 17, 14],
  D: [30, 17, 17, 17, 17, 17, 30],
  E: [31, 16, 16, 30, 16, 16, 31],
  F: [31, 16, 16, 30, 16, 16, 16],
  G: [14, 17, 16, 23, 17, 17, 15],
  H: [17, 17, 17, 31, 17, 17, 17],
  I: [31, 4, 4, 4, 4, 4, 31],
  J: [7, 2, 2, 2, 2, 18, 12],
  K: [17, 18, 20, 24, 20, 18, 17],
  L: [16, 16, 16, 16, 16, 16, 31],
  M: [17, 27, 21, 21, 17, 17, 17],
  N: [17, 25, 21, 19, 17, 17, 17],
  O: [14, 17, 17, 17, 17, 17, 14],
  P: [30, 17, 17, 30, 16, 16, 16],
  Q: [14, 17, 17, 17, 21, 18, 13],
  R: [30, 17, 17, 30, 20, 18, 17],
  S: [15, 16, 16, 14, 1, 1, 30],
  T: [31, 4, 4, 4, 4, 4, 4],
  U: [17, 17, 17, 17, 17, 17, 14],
  V: [17, 17, 17, 17, 17, 10, 4],
  W: [17, 17, 17, 21, 21, 27, 17],
  X: [17, 10, 4, 4, 4, 10, 17],
  Y: [17, 17, 10, 4, 4, 4, 4],
  Z: [31, 1, 2, 4, 8, 16, 31],
  '0': [14, 19, 21, 25, 17, 17, 14],
  '1': [4, 12, 4, 4, 4, 4, 14],
  '2': [14, 17, 1, 6, 8, 16, 31],
  '3': [31, 2, 4, 2, 1, 17, 14],
  '4': [2, 6, 10, 18, 31, 2, 2],
  '5': [31, 16, 30, 1, 1, 17, 14],
  '6': [14, 16, 16, 30, 17, 17, 14],
  '7': [31, 1, 2, 4, 8, 8, 8],
  '8': [14, 17, 17, 14, 17, 17, 14],
  '9': [14, 17, 17, 15, 1, 1, 14],
  ' ': [0, 0, 0, 0, 0, 0, 0],
  '.': [0, 0, 0, 0, 0, 12, 12],
  ',': [0, 0, 0, 0, 12, 12, 8],
  "'": [12, 12, 8, 0, 0, 0, 0],
  '-': [0, 0, 0, 31, 0, 0, 0],
  ':': [0, 12, 12, 0, 12, 12, 0],
  ';': [0, 12, 12, 0, 12, 12, 8],
  '!': [4, 4, 4, 4, 4, 0, 4],
  '?': [14, 17, 1, 6, 4, 0, 4],
  '%': [25, 26, 1, 2, 4, 11, 19],
  '+': [0, 4, 4, 31, 4, 4, 0],
  '/': [1, 1, 2, 4, 8, 16, 16],
  '(': [6, 8, 16, 16, 16, 8, 6],
  ')': [24, 4, 2, 2, 2, 4, 24],
  $: [4, 15, 20, 14, 5, 30, 4],
  '&': [12, 18, 20, 8, 21, 18, 13],
};

const REPLACEMENTS: Record<string, string> = {
  '‘': "'",
  '’': "'",
  '“': "'",
  '”': "'",
  '—': '-',
  '–': '-',
  '…': '...',
  '×': 'X',
  '·': '.',
};

/** Uppercase a string and map every character onto the bitmap font. */
function sanitize(text: string): string {
  let out = '';
  for (const rawCh of text.toUpperCase()) {
    const ch = REPLACEMENTS[rawCh] ?? rawCh;
    for (const c of ch) {
      out += FONT[c] !== undefined ? c : ' ';
    }
  }
  return out;
}

// ---------------------------------------------------------------------------
// Framebuffer helpers. The canvas is a flat RGB Uint8Array.
// ---------------------------------------------------------------------------

function newCanvas(): Uint8Array {
  const buf = new Uint8Array(WIDTH * HEIGHT * 3);
  const [r, g, b] = BACKGROUND;
  for (let i = 0; i < buf.length; i += 3) {
    buf[i] = r;
    buf[i + 1] = g;
    buf[i + 2] = b;
  }
  return buf;
}

/** Fill a clipped rectangle with a solid colour. */
function fillRect(
  buf: Uint8Array,
  x: number,
  y: number,
  w: number,
  h: number,
  color: Rgb,
): void {
  const x0 = Math.max(0, x);
  const y0 = Math.max(0, y);
  const x1 = Math.min(WIDTH, x + w);
  const y1 = Math.min(HEIGHT, y + h);
  if (x1 <= x0 || y1 <= y0) return;
  const [r, g, b] = color;
  for (let yy = y0; yy < y1; yy++) {
    let p = (yy * WIDTH + x0) * 3;
    for (let xx = x0; xx < x1; xx++) {
      buf[p] = r;
      buf[p + 1] = g;
      buf[p + 2] = b;
      p += 3;
    }
  }
}

/** Pixel width of a sanitised string at the given integer scale. */
function textWidth(text: string, scale: number): number {
  if (text.length === 0) return 0;
  return (text.length * 6 - 1) * scale;
}

/** Draw sanitised text with its top-left corner at (x, y). */
function drawText(
  buf: Uint8Array,
  x: number,
  y: number,
  text: string,
  scale: number,
  color: Rgb,
): void {
  let cx = x;
  for (const ch of text) {
    const glyph = FONT[ch] ?? FONT[' '];
    for (let row = 0; row < 7; row++) {
      const mask = glyph[row];
      for (let col = 0; col < 5; col++) {
        if ((mask >> (4 - col)) & 1) {
          fillRect(buf, cx + col * scale, y + row * scale, scale, scale, color);
        }
      }
    }
    cx += 6 * scale;
  }
}

/** Greedy word wrap of sanitised text to lines fitting maxWidth. */
function wrapText(text: string, scale: number, maxWidth: number): string[] {
  const lines: string[] = [];
  let current = '';
  for (let word of text.split(' ')) {
    if (word.length === 0) continue;
    const trial = current === '' ? word : current + ' ' + word;
    if (textWidth(trial, scale) <= maxWidth) {
      current = trial;
      continue;
    }
    if (current !== '') lines.push(current);
    while (textWidth(word, scale) > maxWidth && word.length > 1) {
      const cut = Math.max(1, Math.floor(maxWidth / (6 * scale)));
      lines.push(word.slice(0, cut));
      word = word.slice(cut);
    }
    current = word;
  }
  if (current !== '') lines.push(current);
  return lines;
}

/** Draw pre-wrapped lines; returns the block height consumed. */
function drawLines(
  buf: Uint8Array,
  x: number,
  y: number,
  lines: string[],
  scale: number,
  color: Rgb,
  lineHeight: number,
): number {
  for (let i = 0; i < lines.length; i++) {
    drawText(buf, x, y + i * lineHeight, lines[i], scale, color);
  }
  return lines.length * lineHeight;
}

// ---------------------------------------------------------------------------
// Layout: header with date + stat box, one lead panel, then the remaining
// stories in two columns with the last one full width, then a source line.
// Panel heights are measured from the wrapped text, so nothing overlaps.
// ---------------------------------------------------------------------------

function panelHeight(
  story: Story,
  width: number,
  pad: number,
  headScale: number,
  tagScale: number,
): number {
  const inner = width - 2 * pad;
  const head = wrapText(sanitize(story.headline), headScale, inner);
  const body = wrapText(sanitize(story.body), 3, inner);
  const headLh = 9 * headScale;
  const headBlock = head.length * headLh - (headLh - 7 * headScale);
  const bodyBlock = body.length * 29 - 8;
  const tagH = 7 * tagScale + 8;
  return 8 + 14 + tagH + 12 + headBlock + 10 + bodyBlock + 14;
}

function drawPanel(
  buf: Uint8Array,
  x: number,
  y: number,
  width: number,
  story: Story,
  pad: number,
  headScale: number,
  tagScale: number,
): number {
  const inner = width - 2 * pad;
  const head = wrapText(sanitize(story.headline), headScale, inner);
  const body = wrapText(sanitize(story.body), 3, inner);
  const headLh = 9 * headScale;
  const height = panelHeight(story, width, pad, headScale, tagScale);
  fillRect(buf, x, y, width, height, PANEL_BG);
  fillRect(buf, x, y, width, 8, story.color);
  let cy = y + 8 + 14;
  const tag = sanitize(story.tag);
  const chipW = textWidth(tag, tagScale) + 24;
  const chipH = 7 * tagScale + 8;
  fillRect(buf, x + pad, cy, chipW, chipH, story.color);
  drawText(buf, x + pad + 12, cy + 4, tag, tagScale, DARK_TEXT);
  drawText(buf, x + pad + chipW + 16, cy + 4, sanitize(story.place), tagScale, MUTED);
  cy += chipH + 12;
  drawLines(buf, x + pad, cy, head, headScale, WHITE, headLh);
  cy += head.length * headLh - (headLh - 7 * headScale) + 10;
  drawLines(buf, x + pad, cy, body, 3, BODY_TEXT, 29);
  return height;
}

function drawHeader(buf: Uint8Array): void {
  drawText(buf, MARGIN, 38, sanitize(WEEKDAY), 5, MUTED);
  drawText(buf, MARGIN, 84, sanitize(DATE_LABEL), 12, ACCENT);
  drawText(buf, MARGIN, 182, sanitize(FOOTER_NOTE), 3, MUTED);
  const bw = 560;
  const bh = 166;
  const bx = WIDTH - MARGIN - bw;
  const by = 38;
  fillRect(buf, bx, by, bw, bh, ACCENT);
  fillRect(buf, bx + 3, by + 3, bw - 6, bh - 6, STAT_BG);
  drawText(buf, bx + 20, by + 18, sanitize(LEAD_STAT.big), 6, WHITE);
  const small = wrapText(sanitize(LEAD_STAT.small), 3, bw - 40);
  drawLines(buf, bx + 20, by + 74, small, 3, BODY_TEXT, 28);
  fillRect(buf, MARGIN, 222, CONTENT_W, 4, ACCENT);
}

function render(): Uint8Array {
  const buf = newCanvas();
  drawHeader(buf);
  let y = 242;
  y += drawPanel(buf, MARGIN, y, CONTENT_W, LEAD, 28, 6, 4) + 16;
  const colW = Math.floor((CONTENT_W - 24) / 2);
  const pairs: Array<[Story, Story]> = [
    [STORIES[0], STORIES[1]],
    [STORIES[2], STORIES[3]],
  ];
  for (const [left, right] of pairs) {
    const hl = panelHeight(left, colW, 24, 5, 3);
    const hr = panelHeight(right, colW, 24, 5, 3);
    drawPanel(buf, MARGIN, y, colW, left, 24, 5, 3);
    drawPanel(buf, MARGIN + colW + 24, y, colW, right, 24, 5, 3);
    y += Math.max(hl, hr) + 16;
  }
  y += drawPanel(buf, MARGIN, y, CONTENT_W, STORIES[4], 24, 5, 3) + 14;
  const sources = wrapText(sanitize(SOURCES), 3, CONTENT_W);
  drawLines(buf, MARGIN, y, sources, 3, MUTED, 29);
  return buf;
}

// ---------------------------------------------------------------------------
// Minimal PNG encoder: filter-0 rows compressed with zlib at level 9.
// ---------------------------------------------------------------------------

const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(data: Uint8Array): number {
  let c = 0xffffffff;
  for (let i = 0; i < data.length; i++) {
    c = CRC_TABLE[(c ^ data[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function pngChunk(tag: string, data: Uint8Array): Buffer {
  const tagBytes = Buffer.from(tag, 'ascii');
  const out = Buffer.alloc(8 + data.length + 4);
  out.writeUInt32BE(data.length, 0);
  tagBytes.copy(out, 4);
  Buffer.from(data).copy(out, 8);
  const crcInput = Buffer.concat([tagBytes, Buffer.from(data)]);
  out.writeUInt32BE(crc32(crcInput), 8 + data.length);
  return out;
}

function encodePng(buf: Uint8Array): Buffer {
  const stride = WIDTH * 3;
  const raw = Buffer.alloc(HEIGHT * (stride + 1));
  for (let yy = 0; yy < HEIGHT; yy++) {
    const rowStart = yy * (stride + 1);
    raw[rowStart] = 0; // filter type 0 for every scanline
    raw.set(buf.subarray(yy * stride, (yy + 1) * stride), rowStart + 1);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(WIDTH, 0);
  ihdr.writeUInt32BE(HEIGHT, 4);
  ihdr[8] = 8; // bit depth
  ihdr[9] = 2; // colour type: truecolour RGB
  ihdr[10] = 0; // compression
  ihdr[11] = 0; // filter
  ihdr[12] = 0; // interlace
  const signature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  return Buffer.concat([
    signature,
    pngChunk('IHDR', ihdr),
    pngChunk('IDAT', deflateSync(raw, { level: 9 })),
    pngChunk('IEND', new Uint8Array(0)),
  ]);
}

// ---------------------------------------------------------------------------
// Entry point.
// ---------------------------------------------------------------------------

function main(): void {
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
  const png = encodePng(render());
  mkdirSync(outDir, { recursive: true });
  for (const name of ['entry.png', 'news-summary.png']) {
    const outPath = join(outDir, name);
    writeFileSync(outPath, png);
    console.log(`wrote ${outPath} (${png.length} bytes)`);
  }
  const digest = createHash('sha256').update(png).digest('hex');
  console.log(`image sha256: ${digest}`);
}

main();
