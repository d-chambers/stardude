// The page around the game: a second tab is refused, and blocked storage does not stop the game. node tabs.mjs
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.env.PLAYWRIGHT ?? import.meta.url)('playwright');
const server = spawn('node', [`${import.meta.dirname}/serve.mjs`, '0', ...(process.env.DIST ? [process.env.DIST] : [])]);
const url = await new Promise((r) => server.stdout.once('data', (d) => r(String(d).trim())));
const browser = await chromium.launch();
const play = async (page) => { await page.goto(url); await page.locator('#start:enabled').click({ timeout: 30000 }); };
const started = (page) => page.waitForFunction(() => document.getElementById('cover').hidden, null, { timeout: 20000 });
try {
  const context = await browser.newContext(), a = await context.newPage(), b = await context.newPage();
  await play(a); await started(a);
  await play(b); await b.getByText('already open in another tab').waitFor({ timeout: 5000 });
  await a.close(); await play(b); await started(b);
  const blocked = await (await browser.newContext()).newPage();
  await blocked.addInitScript(() => Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('no', 'SecurityError'); } }));
  await play(blocked); await started(blocked);
  assert.equal(await blocked.locator('#start').isVisible(), false);
  console.log('ok');
} finally { await browser.close(); server.kill(); }
