// Runs in the local renderer's module scope, never in a user-facing page.
// Keep the original mesh functions and the key-eye/key-mouth compositor.
await (async () => {
  async function send(name, body) {
    const rsp = await fetch(studioTarget + name, {method:'POST', body});
    if (!rsp.ok) throw Error('Could not save ' + name);
  }
  if (!keyMouth || !eyes.R.ke || !eyes.L.ke) throw Error('VTS export needs partsgen key eyes and key mouth.');
  const absent = studioRoster.filter(p => !EXPR[p.name] || (p.key && !keyMouth.has(p.key)));
  if (absent.length) throw Error('Missing expression or mouth keys: ' + absent.map(p => p.id).join(', '));
  if (HANDS) await HANDS.loaded;
  const all = draws.slice();
  const png = async (name, canvas) => {
    const bytes = await new Promise(ok => canvas.toBlob(ok, 'image/png'));
    if (!bytes || gl.isContextLost()) throw Error('WebGL capture failed: ' + name);
    await send(name + '.png', bytes);
  };
  const neutral = {...cur};
  const choose = (i, controls={}) => {
    exprName = studioRoster[i].name;
    const e = EXPR[exprName];
    Object.assign(cur, neutral, controls);
    for (const key of EX_KEYS) ex[key] = e[key] || 0;
    for (const key of ['eyeMul','mouthWidth','eyeMulL','eyeMulR']) ex[key] = e[key] ?? 1;
    for (const key in diffW) diffW[key] = 0;
    for (const key of e.diffs || []) diffW[key] = 1;
    kmDirect = e.mouth || {closed:1};
    keyMouth.step(kmDirect, 1, 60);
    browSp.x = null;
  };
  // The viewer caches pins and anchored physics by render timestamp.
  let stamp = 0;
  const snap = async (name, group) => {
    draws.splice(0, draws.length, ...group);
    render(++stamp, 1e-6);
    await png(name, view);
  };
  const face = all.filter(d => d.keyEye || d.mouth || d.p?.diff || d.p?.L.path.startsWith('頭/顔'));
  // Pins that cover the translucent brow are drawn a second time by Keshin.
  // Retain their topmost appearance once, after the brow pass.
  const last = new Map(all.map((d,i) => [d.p,i]));
  const over = all.findIndex(d => d.alpha && d.p?.L.path==='頭/顔/眉毛');
  const body = all.filter((d,i) => d.p && !face.includes(d) && !d.alpha && !d.p.L.hidden && last.get(d.p)===i);
  const firstFace = all.findIndex(d => d.p === pFace);
  if (firstFace < 0 || face.some(d => d.p?.plate)) throw Error('Expected a standard partsgen layered face, not replacement plates.');
  const meta = {id:MODEL_NAME, width:view.width, height:view.height, layers:[]};
  const span = VIEW.half * 2;
  meta.span = span;
  meta.x = VIEW.cx - span/2;
  meta.y = Math.max(VIEW.cy - VIEW.half, (model.yMax || 0) - span*0.97);
  VIEW.cy = meta.y + span/2;
  choose(0);
  await snap('reference', all);

  // Sample geometry in source order. Each strand and accessory keeps its
  // own Keshin2D projection instead of translating the whole illustration.
  const samples = [];
  const register = (nx, ny, point) => {
    const n = (nx+1)*(ny+1);
    const entry = {nx, ny, points:new Float32Array(n*2*27), point};
    samples.push(entry);
    return {nx, ny, sample:samples.length-1};
  };
  for (const d of body) {
    const p = d.p, L = p.L;
    const alpha = p.alpha()*L.opacity;
    if (alpha < 0.004 || L.w <= 4 || L.h <= 4) continue;
    const file = 'Layer' + LAYERS.indexOf(L);
    const c = document.createElement('canvas');
    c.width=L.w; c.height=L.h;
    c.getContext('2d').drawImage(L.img,0,0);
    await png(file,c);
    const step = Math.max(22,Math.min(54,p.cell || 38));
    const grid = register(Math.max(3,Math.min(48,Math.ceil(L.w/step))),
      Math.max(3,Math.min(60,Math.ceil(L.h/step))),
      (u,v,o)=>p.deform(L.x+u*L.w,L.y+v*L.h,o));
    meta.layers.push({file,name:L.name,path:L.path,front:all.indexOf(d)>firstFace,
                      afterBrow:over>=0 && all.indexOf(d)>over,alpha,blend:L.blend,...grid});
  }
  const fh = Math.max(FACE_H, pFace.L.w) * 1.27;
  const fw = fh * view.width/view.height;
  const fx = HX-fw/2, fy = FACE_TOP + FACE_H/2 - fh/2;
  meta.face = register(40,40,(u,v,o)=>pFace.deform(fx+u*fw,fy+v*fh,o));
  meta.features = {};
  for (const [id, group] of Object.entries({EyeR:eyes.R.group,EyeL:eyes.L.group,Mouth:mouth.group})) {
    meta.features[id]=register(18,10,(u,v,o)=>group.apply(fx+u*fw,fy+v*fh,o));
  }
  let frame = 0;
  const o = [0,0];
  const values = [-1,0,1];
  for (const roll of values) for (const pitch of values) for (const yaw of values) {
    choose(0,{yaw:yaw*25,pitch:pitch*20,roll:-roll*19});
    skipDraw = true;
    for (let i=0;i<78;i++) render(stamp+=1000/60,1/60);
    skipDraw = false;
    render(++stamp,1e-6);
    if (roll===0) await png('ref' + (pitch+1) + (yaw+1), view);
    for (const {nx,ny,points,point} of samples) {
      let k = frame*2*(nx+1)*(ny+1);
      for (let j=0;j<=ny;j++) for(let i=0;i<=nx;i++) {
        point(i/nx,j/ny,o);
        points[k++]=(o[0]-meta.x)/span;
        points[k++]=(o[1]-meta.y)/span;
      }
    }
    frame++;
  }
  await send('geometry.bin', new Blob(samples.map(s=>s.points)));
  choose(0);
  skipDraw = true;
  for (let i=0;i<75;i++) render(stamp+=1000/60,1/60);
  skipDraw = false;
  render(++stamp,1e-6);
  VIEW.half=fh/2;
  VIEW.cx=HX + pose.ox;
  VIEW.cy=fy+fh/2 + pose.oy;
  const isEye = d => d.keyEye || d.p?.L.path.startsWith('頭/顔/瞳');
  const isBrow = d => d.p?.L.path==='頭/顔/眉毛';
  await snap('Skin', face.filter(d=>!isEye(d) && !d.mouth && !isBrow(d) && !d.p?.diff));
  for (const side of ['R','L']) {
    const onSide = d=> d.keyEye===side || d.p?.L.name.endsWith(side);
    const eye = face.filter(d=>isEye(d) && onSide(d) && !d.p?.diff && !d.over);
    const white = eye.filter(d=>d.p?.L.name.startsWith('白目'));
    const iris = eye.filter(d=>d.p && !white.includes(d) && d.p.sel2!==NONE);
    choose(0);
    await snap('White'+side,white);
    const saved = iris.map(d=>d.p.sel2);
    for(const d of iris) d.p.sel2=NONE;
    await snap('Iris'+side,iris);
    iris.forEach((d,i)=>{d.p.sel2=saved[i];});
    await snap('Lash'+side,eye.filter(d=>!white.includes(d) && !iris.includes(d)));
    await snap('Brow'+side,face.filter(d=>isBrow(d) && onSide(d) && !d.alpha));
    await snap('Over'+side,face.filter(d=>isBrow(d) && onSide(d) && d.alpha));
    choose(0,{eyeL:0,eyeR:0});
    await snap('Shut'+side,eye);
  }
  const withoutMouth = face.filter(d => !d.mouth && !d.alpha && !d.over);
  for (const [i, preset] of studioRoster.entries()) {
    choose(i);
    if (i && !preset.key) {
      await snap('Face'+i,withoutMouth);
      await snap('OverFace'+i,face.filter(d=>isBrow(d) && d.alpha));
    }
    await snap('Mouth'+i,face.filter(d=>d.mouth));
  }
  if (gl.getError() !== gl.NO_ERROR) throw Error('WebGL error during export');
  await send('description.json', JSON.stringify(meta));
})();
