// The page around the game: a second tab is refused, blocked storage does not stop the game, nor does a server without the thread headers, and files are stored whole. node tabs.mjs
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.env.PLAYWRIGHT ?? import.meta.url)('playwright');
const serve = async (env) => {
  const server = spawn('node', [`${import.meta.dirname}/serve.mjs`, '0', ...(process.env.DIST ? [process.env.DIST] : [])], { env: { ...process.env, ...env } });
  return [server, await new Promise((r) => server.stdout.once('data', (d) => r(String(d).trim())))];
};
const [server, url] = await serve({ PLAIN: '' }), [plain, plainUrl] = await serve({ PLAIN: '1' });
const wait = (s) => new Promise((r) => setTimeout(r, s * 1000));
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
  const page = await (await browser.newContext()).newPage(), cdp = await page.context().newCDPSession(page);
  const ready = () => page.waitForFunction(() => crossOriginIsolated && !document.getElementById('start').disabled, null, { timeout: 20000 });
  await page.goto(`${plainUrl}?log`); await ready();
  assert.equal(page.url(), `${plainUrl}?log=`);
  await cdp.send('Page.reload', { ignoreCache: true }); // A hard reload goes past the service worker.
  await wait(1); await ready();
  await page.locator('#start').click(); await started(page);
  // While a file is being written its last whole version stays stored, and then the new one is, even if the clock has not moved on.
  const stored = await page.evaluate(async () => {
    const { FS } = Module, wait = () => new Promise((r) => setTimeout(r, 1000)), clock = Date.now;
    const result = (request) => new Promise((resolve, reject) => { request.onsuccess = () => resolve(request.result); request.onerror = () => reject(request.error); });
    const db = await result(indexedDB.open('/megamod'));
    const size = async () => { await wait(); return (await result(db.transaction('FILE_DATA').objectStore('FILE_DATA').get('/megamod/test'))).contents.length; };
    FS.writeFile('/megamod/test', new Uint8Array(100));
    const sizes = [await size()], now = clock();
    Date.now = () => now;
    const file = FS.open('/megamod/test', 'w');
    FS.write(file, new Uint8Array(10), 0, 10);
    FS.writeFile('/megamod/other', 'This starts the storing');
    sizes.push(await size());
    FS.write(file, new Uint8Array(10), 0, 10);
    FS.close(file);
    sizes.push(await size());
    Date.now = clock;
    return sizes;
  });
  assert.deepEqual(stored, [100, 100, 20]);
  // Saves of the plain game that was at this address are copied once: to their own slot, or a free one if that is taken.
  const mover = await (await browser.newContext()).newPage();
  await mover.goto(`${url}hd/?log`); await mover.waitForURL(`${url}?log`); // The former address of this page
  const put = (name, files) => mover.evaluate(([name, files]) => new Promise((resolve, reject) => {
    const request = indexedDB.open(name, 21);
    request.onupgradeneeded = () => request.result.createObjectStore('FILE_DATA').createIndex('timestamp', 'timestamp');
    request.onsuccess = () => {
      const work = request.result.transaction('FILE_DATA', 'readwrite'), time = new Date();
      for (const folder of [name, `${name}/save`]) if (folder !== name) work.objectStore('FILE_DATA').put({ timestamp: time, mode: 0o40777 }, folder);
      for (const [file, byte] of files) work.objectStore('FILE_DATA').put({ timestamp: time, mode: 0o100666, contents: new Uint8Array([byte]) }, `${name}/save/${file}`);
      work.oncomplete = () => { request.result.close(); resolve(); };
      work.onerror = reject;
    };
  }), [name, files]);
  await put('/uqm', [['uqmsave.00', 1], ['uqmsave.07', 2]]);
  await put('/megamod', [['uqmsave.00', 3]]);
  const saves = () => mover.evaluate(() => Module.FS.readdir('/megamod/save').filter((n) => n[0] !== '.').sort().map((n) => `${n.slice(-2)}:${Module.FS.readFile(`/megamod/save/${n}`)[0]}`).join(' '));
  await play(mover); await started(mover);
  assert.equal(await saves(), '00:3 01:1 07:2');
  await mover.evaluate(() => Module.FS.unlink('/megamod/save/uqmsave.07'));
  await wait(1); await play(mover); await started(mover);
  assert.equal(await saves(), '00:3 01:1', 'a deleted save came back');
  console.log('ok');
} finally { await browser.close(); server.kill(); plain.kill(); }
