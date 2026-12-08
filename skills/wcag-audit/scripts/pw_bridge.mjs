#!/usr/bin/env node
// Line-JSON RPC bridge so the Python scripts can drive Playwright (fallback when agent-browser is absent).
import { createRequire } from 'node:module';
import { createInterface } from 'node:readline';
import { existsSync } from 'node:fs';
import { join, resolve } from 'node:path';

const roots = [process.cwd(), resolve(process.cwd(), 'qa'), resolve(process.cwd(), '..', 'qa'), process.env.A11Y_AUDIT_NODE_PATH].filter(Boolean);
let chromium;
for (const root of roots) {
  if (!existsSync(join(root, 'node_modules', 'playwright'))) continue;
  chromium = createRequire(join(root, 'noop.js'))('playwright').chromium;
  break;
}
if (!chromium) {
  try { chromium = createRequire(import.meta.url)('playwright').chromium; } catch {}
}
if (!chromium) {
  console.error('playwright not found. Install it, or set A11Y_AUDIT_NODE_PATH to a dir with node_modules/playwright.');
  process.exit(3);
}

let browser, page;
const ensurePage = async () => { if (!page) await newPage(); };
const newPage = async () => {
  browser = await chromium.launch(process.env.A11Y_AUDIT_CHROME ? { executablePath: process.env.A11Y_AUDIT_CHROME } : {});
  page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, ignoreHTTPSErrors: true })).newPage();
};
const handlers = {
  ping: async () => true,
  open: async ({ url }) => {
    await ensurePage();
    await page.goto(url, { waitUntil: 'load' });
  },
  // Direct evaluate: runs over CDP, so page CSP cannot block probes.
  eval: async ({ js }) => { await ensurePage(); return page.evaluate(js); },
  press: async ({ key }) => { await ensurePage(); return page.keyboard.press(key); },
  press_probe: async ({ key, js }) => { await ensurePage(); await page.keyboard.press(key); return page.evaluate(js); },
  viewport: async ({ width, height }) => { await ensurePage(); return page.setViewportSize({ width, height }); },
  media: async ({ scheme, reducedMotion }) => {
    await ensurePage();
    return page.emulateMedia({ colorScheme: scheme, reducedMotion: reducedMotion ? 'reduce' : 'no-preference' });
  },
  close: async () => { if (browser) await browser.close(); browser = undefined; page = undefined; },
};

const rl = createInterface({ input: process.stdin });
for await (const line of rl) {
  let reply;
  try {
    const msg = JSON.parse(line);
    reply = { ok: true, result: await handlers[msg.op](msg) };
  } catch (e) {
    reply = { ok: false, error: String(e && e.message || e).split('\n')[0] };
  }
  process.stdout.write(JSON.stringify(reply ?? { ok: true }) + '\n');
}
