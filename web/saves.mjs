// Flies off, saves, closes the browser, and loads the save in a new one: node saves.mjs
// BROWSER: chromium, firefox or webkit. URL: a published copy to test instead of dist/. PLAIN=1: serve without the thread headers. PACKS="hd voices": tick these.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
const kind = process.env.BROWSER ?? 'chromium', wait = (s) => new Promise((r) => setTimeout(r, s * 1000));
const browser = createRequire(process.env.PLAYWRIGHT ?? import.meta.url)('playwright')[kind];
const packs = (process.env.PACKS ?? '').split(' ').filter(Boolean);
const shots = `${import.meta.dirname}/build/shots/saves-${[kind, ...packs].join('-')}${process.env.URL ? '-live' : ''}`;
const profile = mkdtempSync(path.join(tmpdir(), 'uqm-'));
const server = process.env.URL ? null : spawn('node', [`${import.meta.dirname}/serve.mjs`, '0', ...(process.env.DIST ? [process.env.DIST] : [])]);
const url = process.env.URL ?? await new Promise((r) => server.stdout.once('data', (d) => r(String(d).trim())));
mkdirSync(shots, { recursive: true });
let context, page;

async function open() {
  context = await browser.launchPersistentContext(profile, { viewport: { width: 1000, height: 780 } });
  page = await context.newPage();
  await page.goto(`${url}?arg=--skipintro`);
  // The page may reload itself once to get its threads.
  await page.waitForFunction(() => crossOriginIsolated && !document.getElementById('start').disabled, null, { timeout: 60000 });
  for (const name of packs) await page.locator(`#${name}`).check();
  await page.locator('#start').click();
  await page.waitForFunction(() => document.getElementById('cover').hidden, null, { timeout: 60000 });
  await press(8);
}
async function press(...steps) {
  for (const step of steps) {
    if (typeof step === 'number') await wait(step);
    else await page.keyboard.press(step, { delay: 120 }), await wait(0.2);
  }
}
/** The view of space, without the menu beside it. */
async function view(name) {
  await page.screenshot({ path: `${shots}/${name}.png` });
  const text = await page.evaluate(() => {
    const { data } = document.getElementById('canvas').getContext('2d').getImageData(0, 0, canvas.width * 0.765, canvas.height);
    let s = '';
    for (let i = 0; i < data.length; i += 8192) s += String.fromCharCode(...data.subarray(i, i + 8192));
    return btoa(s);
  });
  return Buffer.from(text, 'base64');
}
const saveFile = () => page.evaluate(() => Array.from(Module.FS.readFile('/megamod/save/uqmsave.00'), (b) => b.toString(16).padStart(2, '0')).join(''));
const differing = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) n += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 60; return n; };

try {
  await open();
  // Difficulty, then the names of the captain and the ship
  await press('Enter', 2, 'Enter', 6, 'a', 'Enter', 0.5, 'b', 'Enter', 1, 'Space', 1);
  const fresh = await view('0-new');
  await press('ArrowUp', 'Enter', 1); // Navigate
  // Only a nudge: a loaded ship flies on at its saved speed, and near the sun the game changes its zoom.
  await page.keyboard.down('ArrowUp'); await wait(0.4); await page.keyboard.up('ArrowUp');
  await press(2, 'Space', 1);
  const moved = differing(fresh, await view('1-moved'));
  await press('ArrowDown', 'ArrowDown', 'Enter', 1, 'Enter', 2, 'Enter', 2, 't', 'e', 's', 't', 'Enter', 2);
  await page.screenshot({ path: `${shots}/2-saved.png` });
  const file = await saveFile();
  await context.close();
  await open();
  assert.equal(await saveFile(), file, 'the save file did not survive the restart');
  await press('ArrowDown', 'Enter', 4);
  await page.screenshot({ path: `${shots}/3-list.png` });
  await press('Enter', 4);
  const loaded = differing(fresh, await view('4-loaded'));
  console.log(`${kind}: save of ${file.length / 2} bytes; pixels unlike a new game: ${moved} when saved, ${loaded} when loaded`);
  assert.ok(moved > 100, 'the ship did not move, so this proves nothing');
  assert.ok(loaded > 100, 'the loaded game is a new game');
  assert.ok(loaded < 1000 * (packs.includes('hd') ? 4 : 1), 'more than the ship differs, so this is not the saved place');
  console.log('ok');
} finally { await context?.close().catch(() => {}); server?.kill(); rmSync(profile, { recursive: true, force: true }); }
