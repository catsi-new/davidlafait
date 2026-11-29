// Aperçu local d'une nouvelle thématique, sans publier :
//   node scripts/apercu.mjs <slug> [id-carte] [dossier-sortie]
// Sert le site comme Vercel (adresses sans .html) et produit 4 captures :
// accueil (grille), thématique sur ordinateur et téléphone, page d'une carte.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/usr/local/lib/node_modules/');
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = await import('playwright')); }
const [slug, carte, out = '/home/user/workspace'] = process.argv.slice(2);
if (!slug) { console.error('usage : node scripts/apercu.mjs <slug> [id-carte] [sortie]'); process.exit(1); }
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json', '.xml': 'application/xml', '.txt': 'text/plain' };
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index';
  let f = path.join(root, p); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f += '.html';
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end('404'); }
  r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0);
const base = `http://localhost:${srv.address().port}`;
const b = await chromium.launch();
const shot = async (url, file, vp, opts = {}) => {
  const p = await b.newPage({ viewport: vp, deviceScaleFactor: vp.width < 500 ? 2 : 1 });
  await p.goto(base + url, { waitUntil: 'networkidle' });
  if (opts.sel) await p.locator(opts.sel).first().scrollIntoViewIfNeeded();
  await p.screenshot({ path: path.join(out, file), fullPage: !!opts.full });
  console.log(path.join(out, file)); await p.close();
};
const PC = { width: 1280, height: 900 }, TEL = { width: 390, height: 844 };
await shot('/', `apercu-${slug}-accueil.png`, PC, { sel: `li[data-slug="${slug}"]` });
await shot(`/thematiques/${slug}`, `apercu-${slug}-ordi.png`, PC, { full: true });
await shot(`/thematiques/${slug}`, `apercu-${slug}-tel.png`, TEL);
if (carte) await shot(`/cartes/${carte}`, `apercu-${slug}-carte.png`, PC);
await b.close(); srv.close();
