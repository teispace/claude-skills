#!/usr/bin/env node
// Renders an HTML page to PNG frames by driving an installed Chrome, Edge or Chromium.
// No packages: Node 22 has the WebSocket this needs. Called by `studio.py render`.
//
//   node render_html.mjs job.json
//
// Job: { chrome, root, page, out, width, height, fps, frames: [0, 1, ...], workers, transparent, data }
//
// The page shows a moment when asked. In order of preference:
//   window.seek(seconds, frame)  called for each frame; may return a promise
//   nothing                      CSS and Web Animations are paused and set to the moment
// window.ready, if there is one, is awaited first. window.studio holds `data`.

import { spawn } from 'node:child_process';
import { createReadStream, existsSync } from 'node:fs';
import { mkdir, mkdtemp, readFile, realpath, rename, rm, stat, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import path from 'node:path';

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.woff2': 'font/woff2', '.woff': 'font/woff',
  '.ttf': 'font/ttf', '.otf': 'font/otf', '.wasm': 'application/wasm', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json',
};

// Unreferenced, so a wait that lost its race does not keep the program open.
const sleep = (ms) => new Promise((done) => setTimeout(done, ms).unref());

class Problem extends Error {}

/** Serves the project folder to this computer only, so modules, fonts and textures load as on a site. */
async function serve(root) {
  const base = await realpath(root);
  const server = createServer(async (req, res) => {
    try {
      const wanted = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      const file = await realpath(path.join(base, wanted));
      const inside = path.relative(base, file);
      if (inside.startsWith('..') || path.isAbsolute(inside) || !(await stat(file)).isFile()) throw new Error();
      res.writeHead(200, { 'content-type': TYPES[path.extname(file).toLowerCase()] ?? 'application/octet-stream' });
      createReadStream(file).pipe(res);
    } catch {
      res.writeHead(404).end();
    }
  });
  await new Promise((ok, no) => server.once('error', no).listen(0, '127.0.0.1', ok));
  return { base, port: server.address().port, close: () => { server.closeAllConnections(); server.close(); } };
}

async function launch(chrome) {
  const profile = await mkdtemp(path.join(tmpdir(), 'studio-chrome-'));
  const flags = ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--mute-audio', '--hide-scrollbars',
    '--force-color-profile=srgb', '--font-render-hinting=none', '--disable-renderer-backgrounding', '--disable-background-timer-throttling',
    '--disable-backgrounding-occluded-windows', '--enable-unsafe-swiftshader', ...(process.env.CHROME_FLAGS ?? '').split(' ').filter(Boolean)];
  if (process.getuid?.() === 0) flags.push('--no-sandbox'); // Chrome refuses to start as root otherwise
  const child = spawn(chrome, [...flags, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  let said = '';
  child.stderr.on('data', (d) => { said = (said + d).slice(-2000); });
  child.on('error', (e) => { said += e.message; });
  const portFile = path.join(profile, 'DevToolsActivePort');
  const close = async () => {
    if (child.exitCode === null) {
      child.kill();
      await Promise.race([new Promise((done) => child.once('exit', done)), sleep(3000)]);
      if (child.exitCode === null) child.kill('SIGKILL');
    }
    await rm(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }).catch(() => {});
  };
  for (let i = 0; i < 300; i++) {
    if (existsSync(portFile)) {
      const [port, where] = (await readFile(portFile, 'utf8')).split('\n');
      if (where) return { url: `ws://127.0.0.1:${port}${where}`, close };
    }
    if (child.exitCode !== null) break;
    await sleep(100);
  }
  await close();
  throw new Problem(`The browser did not start: ${chrome}\n${said.trim()}`);
}

/** The DevTools protocol: numbered calls out, answers and events back. */
async function connect(url) {
  const socket = new WebSocket(url);
  await new Promise((ok, no) => { socket.onopen = ok; socket.onerror = () => no(new Problem('Could not reach the browser.')); });
  const waiting = new Map();
  const listeners = new Set();
  let next = 1;
  socket.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    if (!m.id) return listeners.forEach((f) => f(m));
    const call = waiting.get(m.id);
    waiting.delete(m.id);
    if (m.error) call?.no(new Problem(`${call.method}: ${m.error.message}`));
    else call?.ok(m.result);
  };
  socket.onclose = () => { waiting.forEach((c) => c.no(new Problem('The browser closed. It may have run out of memory; use fewer workers.'))); waiting.clear(); };
  return {
    on: (f) => listeners.add(f),
    send: (method, params = {}, sessionId) => new Promise((ok, no) => {
      const id = next++;
      waiting.set(id, { ok, no, method });
      socket.send(JSON.stringify({ id, method, params, sessionId }));
    }),
    close: () => socket.close(),
  };
}

async function openPage(browser, job, address) {
  const { targetId } = await browser.send('Target.createTarget', { url: 'about:blank', newWindow: true }); // a tab behind another one may never decode its pictures
  const { sessionId } = await browser.send('Target.attachToTarget', { targetId, flatten: true });
  const send = (method, params) => browser.send(method, params, sessionId);
  const trouble = [];
  let loaded;
  const load = new Promise((done) => { loaded = done; });
  browser.on((m) => {
    if (m.sessionId !== sessionId) return;
    const p = m.params;
    if (m.method === 'Page.loadEventFired') loaded();
    if (m.method === 'Runtime.exceptionThrown') trouble.push(p.exceptionDetails.exception?.description ?? p.exceptionDetails.text);
    if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') trouble.push(p.args.map((a) => a.value ?? a.description).join(' '));
    if (m.method === 'Network.responseReceived' && p.response.status >= 400 && !p.response.url.endsWith('/favicon.ico')) trouble.push(`${p.response.status} ${p.response.url}`);
    if (m.method === 'Network.loadingFailed' && !p.canceled) trouble.push(`Could not load a ${p.type.toLowerCase()}: ${p.errorText}`);
  });
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Problem(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  await Promise.all([send('Page.enable'), send('Runtime.enable'), send('Network.enable'), send('Emulation.setFocusEmulationEnabled', { enabled: true })]);
  await send('Emulation.setDeviceMetricsOverride', { width: job.width, height: job.height, deviceScaleFactor: 1, mobile: false });
  if (job.transparent) await send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `window.studio = ${JSON.stringify({ ...job.data, rendering: true })};` });
  await send('Page.navigate', { url: address });
  const within = (seconds, what, wait) => Promise.race([wait, sleep(seconds * 1000).then(() => {
    throw new Problem(`${what} did not finish in ${seconds} s.${trouble.length ? `\n  ${trouble[0]}` : ''}`);
  })]);
  await within(30, `Loading ${address}`, load);
  await within(120, 'window.ready, a font or a picture', evaluate(`(async () => {
    await window.ready;
    await document.fonts.ready;
    await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
  })()`));
  if (trouble.length) throw new Problem(`The page has errors:\n  ${[...new Set(trouble)].slice(0, 8).join('\n  ')}`);
  return {
    trouble,
    async shoot(frame) {
      await within(300, `Frame ${frame}`, evaluate(`(async () => {
        const t = ${frame / job.fps};
        if (window.seek) await window.seek(t, ${frame});
        else for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
        await Promise.race([new Promise((r) => requestAnimationFrame(r)), new Promise((r) => setTimeout(r, 200))]);
      })()`));
      const { data } = await send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true,
        clip: { x: 0, y: 0, width: job.width, height: job.height, scale: 1 } });
      return Buffer.from(data, 'base64');
    },
  };
}

async function main() {
  if (!process.argv[2]) throw new Problem('Usage: node render_html.mjs job.json');
  if (typeof WebSocket === 'undefined') throw new Problem(`Node 22 or newer is needed. This is ${process.version}.`);
  const job = JSON.parse(await readFile(process.argv[2], 'utf8'));
  await mkdir(job.out, { recursive: true });
  const site = await serve(job.root);
  let chrome, browser;
  const stop = async () => { browser?.close(); await chrome?.close(); site.close(); };
  for (const signal of ['SIGINT', 'SIGTERM']) process.once(signal, () => stop().finally(() => process.exit(130)));
  try {
    const inside = path.relative(site.base, await realpath(job.page)).split(path.sep).map(encodeURIComponent).join('/');
    chrome = await launch(job.chrome);
    browser = await connect(chrome.url);
    const queue = [...job.frames];
    const total = queue.length;
    let done = 0;
    let told = Date.now();
    const work = async () => {
      const page = await openPage(browser, job, `http://127.0.0.1:${site.port}/${inside}`);
      for (let frame; (frame = queue.shift()) !== undefined;) {
        const png = await page.shoot(frame);
        if (page.trouble.length) throw new Problem(`Frame ${frame}: ${page.trouble[0]}`);
        const file = path.join(job.out, `f${String(frame).padStart(5, '0')}.png`);
        await writeFile(`${file}.part`, png);
        await rename(`${file}.part`, file); // a stopped run leaves no half frames
        done++;
        if (Date.now() - told > 5000) { told = Date.now(); console.log(`  ${done} of ${total}`); }
      }
    };
    await Promise.all(Array.from({ length: Math.min(job.workers ?? 1, total) }, work));
  } finally {
    await stop();
  }
}

main().catch((e) => {
  console.error(e instanceof Problem ? e.message : e.stack);
  process.exit(1);
});
