// From the Keshin2D source root: node /path/to/review.mjs xia /new/output/dir [port]
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { setTimeout as wait } from 'node:timers/promises';

const [model, output, port = '8770'] = process.argv.slice(2);
if (!/^[A-Za-z0-9_-]+$/.test(model || '') || !output || !/^\d+$/.test(port) || +port < 1 || +port > 65535) {
  throw Error('Usage: node review.mjs MODEL NEW_OUTPUT_DIRECTORY [PORT]');
}
const base = 'http://127.0.0.1:' + port;
const roster = JSON.parse(await readFile(new URL('../assets/presets.json', import.meta.url), 'utf8'));
const { CHROME, CHROME_FLAGS, RENDER_FLAGS, profDir, closeChrome } =
  await import(pathToFileURL(path.resolve('partsgen/tools/chromeclose.mjs')));
assert(CHROME, 'Set AVATAR_CHROME to a local Chrome or Edge executable.');
const response = await fetch(base + '/models/' + model + '/model.json', { redirect: 'error', signal: AbortSignal.timeout(10000) });
assert(response.ok, 'Start tools/serve.py with the intended model and use its actual port.');
const spec = await response.json();
assert(spec.keyEye?.L && spec.keyEye?.R && spec.keyMouth?.keys, 'The exported model needs both key eyes and a key mouth.');
await mkdir(path.dirname(path.resolve(output)), { recursive: true });
await mkdir(output);
const file = (name, value) => writeFile(path.join(output, name), value);
const json = (name, value) => file(name, JSON.stringify(value, null, 2) + '\n');

// Use a separate, incognito test profile. Never attach to the user's current browser.
const child = spawn(CHROME, ['--headless=new', ...CHROME_FLAGS, ...RENDER_FLAGS, '--hide-scrollbars',
  '--remote-debugging-port=0', '--user-data-dir=' + profDir('live2dskill'), 'about:blank'],
  { stdio: ['ignore', 'ignore', 'pipe'], windowsHide: true });
let endpoint, socket;
const errors = [];
const report = { model, poses: [], motion: [], errors };

async function connect() {
  endpoint = await new Promise((resolve, reject) => {
    let buffer = '';
    const timer = setTimeout(() => reject(Error('Browser startup timed out')), 25000);
    child.once('error', e => { clearTimeout(timer); reject(e); });
    child.stderr.on('data', chunk => {
      buffer += chunk;
      const found = /DevTools listening on (ws:\/\/127\.0\.0\.1:\d+\/devtools\/browser\/\S+)/.exec(buffer);
      if (found) { clearTimeout(timer); resolve(found[1]); }
    });
  });
  const tabs = await (await fetch('http://' + new URL(endpoint).host + '/json')).json();
  socket = new WebSocket(tabs.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
  let seq = 0;
  const pending = new Map();
  socket.onmessage = ({ data }) => {
    const { id, result, error, method, params } = JSON.parse(data);
    if (pending.has(id)) {
      pending.get(id)(result, error);
      pending.delete(id);
    }
    if (method === 'Runtime.exceptionThrown') errors.push(params.exceptionDetails.exception?.description || params.exceptionDetails.text);
    if (method === 'Network.responseReceived' && params.response.status >= 400)
      errors.push(params.response.status + ' ' + new URL(params.response.url).pathname);
  };
  return (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++seq;
    const timer = setTimeout(() => { pending.delete(id); reject(Error('Timed out: ' + method)); }, 25000);
    pending.set(id, (result, error) => {
      clearTimeout(timer);
      if (error) reject(Error(error.message)); else resolve(result);
    });
    socket.send(JSON.stringify({ id, method, params }));
  });
}

// Count only the viewer's own animation callbacks. No screenshot runs during a timing window.
function instrument() {
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = fn => raf(t => {
    fn(t);
    if (fn.name !== 'frame' || !window.measured) return;
    const data = window.measured;
    data.times.push(t);
    if (data.times.length % 12 === 1) {
      const s = window.__state();
      data.yaw.push(s.life.yaw);
      data.mouth.push(s.life.mo);
      data.expressions.add(s.expr);
    }
  });
}

async function review() {
  const send = await connect();
  const read = async expression => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  const shot = async name => {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    await file(name + '.png', Buffer.from(r.data, 'base64'));
  };
  const pointer = (type, x, y) => send('Input.dispatchMouseEvent', {
    type, x, y, button: type === 'mouseMoved' ? 'none' : 'left', clickCount: type === 'mouseMoved' ? 0 : 1,
  });
  async function click(selector) {
    const point = await read(`new Promise(resolve => {
      const start = performance.now();
      const button = document.querySelector(${JSON.stringify(selector)});
      if (!button) return resolve(null);
      function visible() {
        const r = button.getBoundingClientRect(), x = r.x + r.width/2, y = r.y + r.height/2;
        if (r.width && r.height && button.contains(document.elementFromPoint(x,y))) return resolve([x,y]);
        if (performance.now()-start > 3500) return resolve(null);
        button.scrollIntoView({ block:'center', behavior:'instant' });
        requestAnimationFrame(visible);
      }
      requestAnimationFrame(visible);
    })`);
    assert(point, 'Button unavailable: ' + selector);
    await pointer('mousePressed', ...point);
    await pointer('mouseReleased', ...point);
    await pointer('mouseMoved', 650, 500);
  }
  for (const domain of ['Page','Runtime','Network']) await send(domain + '.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1300, height: 1000, deviceScaleFactor: 1, mobile: false });
  await send('Page.addScriptToEvaluateOnNewDocument', { source: '(' + instrument.toString() + ')()' });
  // Hold neutral tracking while checking shapes so the direction pad never freezes half a blink.
  async function openViewer(still) {
    const url = base + '/index.html?model=' + model + '&hair=1' + (still ? '&yaw=0' : '');
    await send('Page.navigate', { url });
    const end = Date.now() + 90000;
    while (!await read('location.href === ' + JSON.stringify(url) + ' && window.__ready === true')) {
      if (errors.length || Date.now() > end) throw Error(errors[0] || 'Model did not finish loading');
      await wait(300);
    }
  }
  await openViewer(true);
  assert(await read("document.documentElement.lang === 'zh-CN' && typeof window.__preset === 'function'"), 'Check the Simplified Chinese patch.');
  report.device = await read(`(() => {
    const c = document.querySelector('#view'), gl = c.getContext('webgl2');
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    return { canvas:[c.width,c.height], gpu:ext && gl.getParameter(ext.UNMASKED_RENDERER_WEBGL), browser:navigator.userAgent };
  })()`);
  if (!await read("document.querySelector('#exprs').classList.contains('open')")) await click('#exprtoggle');
  await wait(600);
  await shot('controls');
  const buttons = await read("[...document.querySelectorAll('#exprs button[data-name]')].map(b=>[b.dataset.name,b.firstChild.textContent])");
  const missing = roster.filter(p => !buttons.some(([name]) => name === p.name));
  assert(!missing.length, 'Missing buttons: ' + missing.map(p => p.label).join(', '));
  assert.equal(new Set(buttons.map(([name]) => name)).size, buttons.length, 'Duplicate expression IDs');
  const presets = [];
  for (const [index, p] of roster.entries()) {
    assert.equal(buttons.find(([n]) => n === p.name)[1], p.label, 'Wrong label for ' + p.name);
    await click('#exprs button[data-name="' + p.name + '"]');
    await wait(850);
    const pose = await read(`(() => {
      const { expr,life } = window.__state();
      return { ...window.__preset(), expr, selected:document.querySelector('#exprs .on')?.dataset.name,
        eyeR:life.eyeR, eyeL:life.eyeL, opening:life.mo };
    })()`);
    assert(pose.name === p.name && pose.expr === p.name && pose.selected === p.name, 'Not selected: ' + p.label);
    const { key, ...meta } = p;
    const image = String(index + 1).padStart(2, '0') + '-' + p.id;
    await shot(image);
    const { parameters, weights, eyeR, eyeL, opening } = pose;
    presets.push({ ...meta, parameters });
    report.poses.push({ id:p.id, eyeR, eyeL, opening, weight:key ? weights[key] : undefined });
    if (key) {
      assert(spec.keyMouth.keys[key] && parameters.mouth?.[key] === 1, 'No matching mouth key: ' + p.label);
      assert(weights[key] >= 0.8, p.label + ' did not settle on its mouth key: ' + weights[key]);
    }
  }
  await json('expressions.json', { model, source:'Keshin2D / runtime presets', presets });
  console.log(presets.length + ' poses captured; 8 mouth keys verified');

  // Freeze the same nine poses exposed by the viewer's own direction pad.
  await click('#exprs button[data-name="通常"]');
  const preferences = '.sec[data-sec="prefs"]';
  if (!await read('document.querySelector(' + JSON.stringify(preferences) + ').classList.contains("open")')) {
    await click(preferences + ' > .sechead');
  }
  report.directions = [];
  for (let i = 0; i < 9; ++i) {
    await click('#dirs button:nth-child(' + (i + 1) + ')');
    const x = (i % 3 - 1) * 30, y = (1 - Math.floor(i / 3)) * 25;
    const direction = await read(`new Promise(resolve => {
      const start = performance.now();
      function sample() {
        const { mode, yaw, pitch, life } = window.__state();
        const label = document.querySelector('#dirs button.on')?.textContent;
        if (mode === 'manual' && label && Math.abs(yaw - (${x})) < .15 && Math.abs(pitch - (${y})) < .15) {
          resolve({ label, yaw, pitch, eyeR: life.eyeR, eyeL: life.eyeL });
        } else if (performance.now() - start > 8000) resolve(null);
        else requestAnimationFrame(sample);
      }
      requestAnimationFrame(sample);
    })`);
    assert(direction, 'Direction did not settle: ' + i);
    report.directions.push(direction);
    await shot('direction-' + i);
  }
  await click('#dirback');
  await click(preferences + ' > .sechead');
  await read("document.querySelector('#ui').scrollTop = 0");
  assert.equal(await read('window.__state().mode'), 'mouse');
  console.log('9 direction captures; mouse control restored');

  // Measure the real default startup URL with the live tracking controls.
  await openViewer(false);
  for (const mode of ['demo', 'mouse']) {
    await click('#modes button[data-mode="' + mode + '"]');
    if (mode === 'mouse') await click('#talkdemo');
    await wait(3000);
    assert.equal(await read('window.__state().mode'), mode);
    await read('window.measured = { times:[], yaw:[], mouth:[], expressions:new Set() }; true');
    if (mode === 'demo') await wait(16000);
    else {
      const start = performance.now();
      while (performance.now() - start < 14000) {
        const t = (performance.now() - start) / 1000;
        await pointer('mouseMoved', 740 + 410 * Math.sin(t), 500 + 405 * Math.cos(1.4 * t));
        await wait(50);
      }
    }
    const data = await read(`(() => { const m = window.measured; window.measured = null;
      return { ...m, expressions: Array.from(m.expressions) }; })()`);
    await json(mode + '-samples.json', data);
    const { times, yaw, mouth, expressions } = data;
    assert(times.length > 10, 'No animation frame samples');
    const elapsed = times.at(-1) - times[0];
    const dt = times.slice(1).map((t,i) => t - times[i]).sort((a,b) => a-b);
    const span = a => Math.max(...a) - Math.min(...a);
    const fps = 1000 * dt.length / elapsed;
    const stats = { mode, elapsedMs:elapsed, intervals:dt.length, fps, p95ms:dt[Math.ceil(0.95*dt.length)-1],
      over50ms:dt.filter(ms => ms > 50).length, yawRange:span(yaw), mouthRange:span(mouth), expressions };
    report.motion.push(stats);
    console.log(mode, fps.toFixed(1), 'fps; p95', stats.p95ms.toFixed(1), 'ms; >50ms', stats.over50ms);
    assert(stats.yawRange > 1 && (mode === 'demo' ? expressions.length > 1 : stats.mouthRange > 0.05), 'No visible motion: ' + mode);
    await shot(mode);
  }
  assert(!errors.length, errors.join('; '));
  report.targetFps = 60;
  if (report.motion.some(s => s.fps < report.targetFps)) {
    console.warn('Below target. Inspect the raw intervals, device and scene before tuning.');
    process.exitCode = 2;
  }
}

try {
  await review();
} catch (e) {
  errors.push(e.message);
  console.error(e.message);
  process.exitCode = 1;
} finally {
  socket?.close();
  if (child.pid && child.exitCode === null) await closeChrome(child, endpoint);
  await json('report.json', report);
}
