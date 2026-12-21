// Isolated offline render pass for the VTS exporter. Use only with a trusted
// Keshin2D checkout. Only the in-memory module response gets the sampler.
import { createServer } from 'node:http';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { extname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { randomUUID } from 'node:crypto';

const [id, output] = process.argv.slice(2);
if (!/^[a-z0-9_-]+$/i.test(id || '') || !output) throw Error('Usage: node sample.mjs ID NEW_DIRECTORY');
const {CHROME, CHROME_FLAGS, RENDER_FLAGS, closeChrome, profDir} =
  await import(pathToFileURL(resolve('partsgen/tools/chromeclose.mjs')));
if (!CHROME) throw Error('Set AVATAR_CHROME to a local Edge or Chrome executable.');
const load = name => readFile(new URL(name, import.meta.url), 'utf8');
const viewer = await readFile('js/avatar.js','utf8');
const animation = '} else requestAnimationFrame(frame);';
if (viewer.split(animation).length !== 2 || !viewer.includes('window.__preset ='))
  throw Error('Use the supported Keshin2D revision and language patch.');
const key = randomUUID();
const avatar = viewer.replace(animation, '}') + '\nconst studioRoster = ' + await load('../assets/presets.json') +
  ';\nconst studioTarget = "/' + key + '/";\n' + await load('./sample-viewer.js');
const index = (await readFile('index.html','utf8')).replace('<head>', '<head><script>' +
  'const fault=m=>fetch("/'+key+'/error",{method:"POST",body:String(m)});' +
  'addEventListener("error",e=>fault(e.message));' +
  'addEventListener("unhandledrejection",e=>fault(e.reason?.stack||e.reason));</script>');
await mkdir(output);
let origin, endpoint, child, timer;
const {promise:finished,resolve:finish,reject:fail} = Promise.withResolvers();
const types = {'.png':'image/png','.js':'text/javascript','.html':'text/html','.json':'application/json','.css':'text/css'};
const server = createServer(async(req,res)=>{
  try {
    const pathname = new URL(req.url, origin).pathname.slice(1);
    if (req.method==='POST' && req.headers.origin===origin && pathname.startsWith(key+'/')) {
      const name = pathname.slice(key.length+1);
      if (!/^(error|geometry\.bin|description\.json|[A-Za-z0-9_]+\.png)$/.test(name)) throw Error('Unexpected sampler output');
      const chunks = [];
      for await(const buf of req) chunks.push(buf);
      const data = Buffer.concat(chunks);
      if (name==='error') throw Error(data.toString().slice(0,1000));
      await writeFile(resolve(output, name), data, {flag:'wx'});
      res.end('OK');
      if (name==='description.json') finish();
      return;
    }
    if (req.method!=='GET' || !(pathname==='index.html' || pathname==='models/index.json' ||
          /^js\/[\w.-]+\.js$/.test(pathname) || (pathname.startsWith('models/'+id+'/') &&
          /^(model\.json|parts\/[\w.-]+\.png)$/.test(pathname.slice(('models/'+id+'/').length))))) {
      res.writeHead(404); res.end(); return;
    }
    const data = pathname==='index.html'?index:pathname==='js/avatar.js'?avatar:await readFile(pathname);
    res.writeHead(200,{'Content-Type':types[extname(pathname)],'Cache-Control':'no-store'});
    res.end(data);
  } catch(e) {
    res.writeHead(500);res.end();
    fail(e);
  }
});
await new Promise((resolve,reject)=>server.once('error',reject).listen(0,'127.0.0.1',resolve));
origin = 'http://127.0.0.1:'+server.address().port;
try {
  const page = origin+'/index.html?ui=0&bg=transparent&yaw=0&seed=17&hair=1&neckJoin=1&model='+id;
  child = spawn(CHROME,['--headless=new',...CHROME_FLAGS,...RENDER_FLAGS,'--hide-scrollbars',
    '--disable-background-timer-throttling','--force-device-scale-factor=1','--window-size=1152,1152',
    '--remote-debugging-port=0','--user-data-dir='+profDir('live2dskill_vts'),page],
    {stdio:['ignore','ignore','pipe'],windowsHide:true});
  let log='';
  child.stderr.on('data',buf=>{
    if (!endpoint) {
      log=(log+buf).slice(-3000);
      endpoint=log.match(/DevTools listening on (ws:\/\/127\.0\.0\.1:\d+\/devtools\/browser\/\S+)/)?.[1];
    }
  });
  child.once('error',fail);
  child.once('exit',code=>fail(Error('Isolated renderer exited with code '+code)));
  timer=setTimeout(()=>fail(Error('Offline capture timed out. Check WebGL 2 and the model files.')),180000);
  await finished;
} finally {
  clearTimeout(timer);
  server.closeAllConnections();
  server.close();
  if (endpoint) await closeChrome(child, endpoint);
  else if (child && child.exitCode===null) child.kill();
}
