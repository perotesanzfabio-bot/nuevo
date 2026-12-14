// Renderiza sheet.html a PNG: node render-sheet.mjs [salida.png] [escala]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { fileURLToPath } from 'url';
import path from 'path';
const dir = path.dirname(fileURLToPath(import.meta.url));
const out = process.argv[2] || path.join(dir, 'sheet.png');
const scale = Number(process.argv[3] || 1);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 3020 }, deviceScaleFactor: scale });
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
await page.goto('file://' + path.join(dir, 'sheet.html'));
await page.waitForFunction(() => window.SHEET_READY === true, null, { timeout: 15000 }).catch(() => {});
await page.locator('#c').screenshot({ path: out });
await browser.close();
if (errors.length) { console.error('ERRORES:\n' + errors.join('\n')); process.exit(1); }
console.log('ok', out);
