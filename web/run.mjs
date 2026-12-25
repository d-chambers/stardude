// Drives the game in a browser: node run.mjs <outdir> <step>...   step: seconds to wait, a key name, "hold:Key:seconds", or "shot:name"
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
const require = createRequire(process.env.PLAYWRIGHT ?? import.meta.url);
const { chromium } = require('playwright');
const [out, ...steps] = process.argv.slice(2), wait = (s) => new Promise((r) => setTimeout(r, s * 1000));
mkdirSync(out, { recursive: true });
const server = spawn('node', [`${import.meta.dirname}/serve.mjs`, '0', ...(process.env.DIST ? [process.env.DIST] : [])]);
const url = await new Promise((r) => server.stdout.once('data', (d) => r(String(d).trim())));
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage({ viewport: { width: 1000, height: 780 } }), trouble = [];
page.on('pageerror', (e) => trouble.push(`page: ${e.message}`));
page.on('console', (m) => ['error', 'warning'].includes(m.type()) && trouble.push(`${m.type()}: ${m.text().slice(0, 300)}`));
await page.addInitScript(() => {
  window.frames_ = 0; window.peak_ = 0;
  const put = CanvasRenderingContext2D.prototype.putImageData;
  CanvasRenderingContext2D.prototype.putImageData = function (...a) { window.frames_++; return put.apply(this, a); };
  const make = AudioContext.prototype.createScriptProcessor;
  AudioContext.prototype.createScriptProcessor = function (...a) {
    const node = make.apply(this, a), meter = this.createAnalyser(), data = new Float32Array(2048);
    node.connect(meter);
    setInterval(() => { meter.getFloatTimeDomainData(data); for (const v of data) window.peak_ = Math.max(window.peak_, Math.abs(v)); }, 50);
    return node;
  };
});
try {
  await page.goto(url + (process.env.QUERY ?? ''));
  await page.locator('#start:enabled').waitFor({ timeout: 30000 });
  for (const name of (process.env.PACKS ?? '').split(' ').filter(Boolean)) await page.locator(`#${name}`).check();
  await page.locator('#start').click();
  for (const step of steps) {
    const [kind, a, b] = step.split(':');
    if (kind === 'shot') await page.screenshot({ path: `${out}/${a}.png` });
    else if (kind === 'hold') { await page.keyboard.down(a); await wait(+b); await page.keyboard.up(a); }
    else if (kind === 'rate') { const n = await page.evaluate(() => { window.peak_ = 0; return window.frames_; }); await wait(3); console.log('pictures a second', ((await page.evaluate(() => window.frames_)) - n) / 3, 'loudest', (await page.evaluate(() => window.peak_)).toFixed(3)); }
    else if (kind === 'reload') { await page.reload(); await page.locator('#start:enabled').click({ timeout: 30000 }); }
    else if (kind === 'files') console.log('saved files', await page.evaluate(() => { const list = (d) => Module.FS.readdir(d).filter((n) => n[0] !== '.').flatMap((n) => { const f = `${d}/${n}`, st = Module.FS.stat(f); return Module.FS.isDir(st.mode) ? list(f) : [`${f} ${st.size}`]; }); return list('/megamod').join(', '); }));
    else if (/^[\d.]+$/.test(step)) await wait(+step);
    else { await page.keyboard.down(step); await wait(0.12); await page.keyboard.up(step); await wait(0.15); }
  }
} catch (e) { trouble.push(`run: ${e.message}`); }
const log = await page.evaluate(() => log).catch(() => []);
writeFileSync(`${out}/log.txt`, log.join('\n'));
console.log('canvas:', await page.evaluate(() => `${document.getElementById('canvas').width}x${document.getElementById('canvas').height}`));
console.log('status:', await page.locator('#status').textContent().catch(() => '?'), '| cover hidden:', await page.evaluate(() => document.getElementById('cover').hidden).catch(() => '?'));
console.log('trouble:', trouble.slice(0, 12)); console.log(log.slice(-4).join('\n'));
await browser.close(); server.kill();
