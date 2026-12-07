#!/usr/bin/env node
/**
 * Valida ogni espressione matematica di una nota markdown con KaTeX.
 *
 * Uso:  node check_katex.mjs nota.md
 * Uscita 0 se tutte compilano, 1 altrimenti. Conta anche le espressioni.
 *
 * KaTeX viene cercato in node_modules locale, NODE_PATH e cache npx (~/.npm/_npx).
 */
import fs from "fs";
import path from "path";
import { fileURLToPath, pathToFileURL } from "url";

const file = process.argv[2];
if (!file) {
  console.error("uso: node check_katex.mjs nota.md");
  process.exit(2);
}

async function loadKatex() {
  try {
    return await import("katex");
  } catch {}
  const home = process.env.HOME || "";
  const base = path.join(home, ".npm", "_npx");
  let dirs = [];
  try {
    dirs = fs.readdirSync(base).map((d) => path.join(base, d, "node_modules", "katex", "dist", "katex.mjs"));
  } catch {}
  for (const d of dirs) {
    if (fs.existsSync(d)) return await import(pathToFileURL(d).href);
  }
  console.error("katex non trovato: npm i katex oppure npx katex --version");
  process.exit(2);
}

const katex = (await loadKatex()).default;

const src = fs.readFileSync(file, "utf8");
const errors = [];
let n = 0;

const render = (tex, display) => {
  n++;
  try {
    katex.renderToString(tex, { displayMode: display, throwOnError: true, strict: false });
  } catch (e) {
    const line = src.slice(0, 0).length; // segnaposto: il contesto è nel testo
    errors.push({ tex: tex.slice(0, 160), msg: String(e.message).replace(/\n/g, " ").slice(0, 200) });
  }
};

const rest = src.replace(/\$\$([\s\S]+?)\$\$/g, (_m, tex) => (render(tex, true), " "));
for (const m of rest.matchAll(/\$([^$\n]+?)\$/g)) render(m[1], false);

console.log(`espressioni: ${n} | errori: ${errors.length}`);
for (const e of errors) console.log(`- ${e.msg}\n  ${e.tex}`);
process.exit(errors.length ? 1 : 0);
