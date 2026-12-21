"""Build a native face-tracking rig from a sampled Keshin2D character."""
from dataclasses import dataclass
import json

import numpy as np
from PIL import Image

from moc3 import Rig, keys

ANGLES = {p: (-30, 0, 30) for p in ('ParamAngleX', 'ParamAngleY', 'ParamAngleZ')}
# Separate weights keep VTS fades from sweeping across unrelated presets.
FACE = tuple(f'ParamKFace{i:02}' for i in range(26))
VISEME = tuple(f'ParamKVoice{i:02}' for i in range(9))
JAW = 'ParamMouthOpenY'
SMILE = 'ParamMouthForm'
SIZE = 4096


def grid(nx, ny):
    x, y = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1))
    v = np.arange(x.size).reshape(x.shape)[:-1, :-1].flatten()
    tri = v[:, None] + np.array([0, 1, nx+1, 1, nx+2, nx+1])
    return np.column_stack((x.flatten(), y.flatten())), tri.flatten()


@dataclass
class Region:
    page: int
    source: np.ndarray
    uv: np.ndarray

    def map(self, points):
        return self.uv[0] + points * (self.uv[1] - self.uv[0])


def make_atlas(source, meta, dest, roster):
    # Keep the normal, tracking-driven facial features at capture resolution.
    # Full-face expression variants and the high-res hair need less atlas space.
    parts = [e['file'] for e in meta['layers']]
    names = parts + ['Skin']
    for side in 'LR':
        names.extend(t+side for t in ['Iris', 'White', 'Lash', 'Shut', 'Brow', 'Over'])
    for i, p in enumerate(roster):
        if i and not p.get('key'):
            names += [f'Face{i}', f'OverFace{i}']
        names.append(f'Mouth{i}')
    sprites = []
    for name in names:
        with Image.open(source / (name + '.png')) as im:
            bounds = im.getbbox()
            if bounds is None:
                if name.startswith(('Over', 'Brow', 'Layer')):
                    continue
                raise ValueError('Empty render: '+name)
            if name in parts:
                bounds = (0, 0, *im.size)
            box = np.array(bounds).reshape(2, 2) / im.size
            tile = im.crop(bounds).convert('RGBA')
        ratio = 1
        if name in parts:
            ratio = min(1, 2010/meta['span'])
        elif name.startswith('Face'):
            ratio = min(1, 500/tile.height)
        ratio = min(ratio, (SIZE-16)/max(tile.size))
        if ratio < 1:
            tile = tile.resize(tuple(max(2,round(n*ratio)) for n in tile.size), Image.Resampling.LANCZOS)
        sprites.append((name, box, tile))
    pages, rows, regions = [], [], {}
    gap = 6
    for name, box, tile in sorted(sprites, key=lambda e:-e[2].height):
        w, h = tile.size
        shelf = next((r for r in rows if r[2]+w+gap <= SIZE and h <= r[3]), None)
        if shelf is None:
            y = rows[-1][1]+rows[-1][3]+2*gap if rows else gap
            if not pages or y+h+gap > SIZE:
                pages.append(Image.new('RGBA', (SIZE, SIZE)))
                y = gap
            shelf = [len(pages)-1,y,gap,h]
            rows.append(shelf)
        page, y, x, _ = shelf
        pages[page].paste(tile,(x,y))
        regions[name] = Region(page, box, np.array([[x,y],[x+w,y+h]])/SIZE)
        shelf[2] += w+2*gap
    dest.mkdir()
    files = []
    for i, page in enumerate(pages):
        path = dest / f'texture_{i:02}.png'
        page.save(path, compress_level=4)
        files.append(dest.name + '/' + path.name)
    return regions, files


def build_rig(samples, dest, name, roster):
    meta = json.loads((samples/'description.json').read_text(encoding='utf8'))
    regions, textures = make_atlas(samples, meta, dest / (name+'.4096'), roster)
    geo = np.fromfile(samples/'geometry.bin', dtype='<f4')
    data = {}
    offset = 0
    for layer in meta['layers']+[meta['face']]+list(meta['features'].values()):
        n = (layer['nx']+1)*(layer['ny']+1)
        size = 27*n*2
        data[layer['sample']] = geo[offset:offset+size].reshape(27,n,2)
        offset += size
    if offset != geo.size or not np.isfinite(geo).all():
        raise ValueError('Incomplete or non-finite viewer geometry')

    r = Rig(2048,2048)
    nface = sum(not p.get('key') for p in roster)
    nmouth = len(roster)-nface
    if (nface,nmouth) != (26,8) or any(p.get('key') for p in roster[:nface]):
        raise ValueError('Expected 26 facial states followed by 8 mouth poses')
    for param in [*ANGLES,'ParamBodyAngleX','ParamBodyAngleY']:
        r.parameter(param,-30,0,30)
    for param in ('ParamEyeBallX','ParamEyeBallY','ParamBrowLY','ParamBrowRY',SMILE):
        r.parameter(param,-1,0,1)
    for param in ('ParamEyeLOpen','ParamEyeROpen'):
        r.parameter(param,0,1,1)
    r.parameter(JAW,0,0,1)
    r.parameter('ParamBreath',0,0.5,1)
    for group in (FACE,VISEME):
        for i, axis in enumerate(group):
            r.parameter(axis,0,int(i==0),1)

    # A common parent moves the entire puppet. The 27 measured head/body
    # keyforms underneath it always use the same coordinate system.
    base,_ = grid(2,2)
    axes = {'ParamBodyAngleX':(-30,0,30),'ParamBodyAngleY':(-30,0,30),'ParamBreath':(0,1)}
    def posture(v):
        x, y = (2*base-1).T
        lean = v['ParamBodyAngleX']/30
        rise = v['ParamBodyAngleY']/30
        breath = (v['ParamBreath']-0.5)
        return np.column_stack((x + (1-y)*lean*.055, y - (1-y)*(.028*rise+.012*breath) + .024*lean*x))
    root = r.warp('Posture',-1,axes,2,2,[(1,posture(v)) for v in keys(axes)])
    face = meta['face']
    head = r.warp('FaceSurface',root,ANGLES,face['nx'],face['ny'],
                  [(1,xy) for xy in data[face['sample']]])

    anchors = {k:r.warp(k+'Plane',root,ANGLES,f['nx'],f['ny'],
                        [(1,xy) for xy in data[f['sample']]])
               for k,f in meta['features'].items()}

    # Hair bends near its ends only. The texture and the hairpin retain the
    # original pose samples. Physics has no dependency on an external plugin.
    def hair_axis(d):
        if d['path'] in ('後ろ髪','結び髪'):
            return 'ParamHairBack'
        if d['path'] in ('頭/前髪','頭/ピン留め'):
            return 'ParamHairFront'
        return None
    parents = {None:root}
    for d in meta['layers']:
        axis = hair_axis(d)
        if axis in parents or d['file'] not in regions:
            continue
        r.parameter(axis,-1,0,1)
        q,_ = grid(1,8)
        motion = np.zeros_like(q)
        motion[:,0] = np.clip((q[:,1]-.32)/.58,0,1)**2 * (.037 if axis.endswith('Back') else .017)
        parents[axis] = r.warp(axis[5:],root,{axis:(-1,0,1)},1,8,[(1,q+t*motion) for t in (-1,0,1)])

    def add_layer(layer):
        tag = layer['file']
        if tag not in regions:
            return
        reg = regions[tag]
        g,tri = grid(layer['nx'],layer['ny'])
        forms = [(min(1,layer['alpha']),f) for f in data[layer['sample']]]
        r.mesh(tag,parents[hair_axis(layer)],ANGLES,forms,reg.page,reg.map(g),tri)

    for d in meta['layers']:
        if not d['front']:
            add_layer(d)

    def patch(tag, bindings, transform, div=(6,5), clips=(), alias=None):
        if tag not in regions:
            return
        reg = regions[tag]
        lo, hi = reg.source
        g, tri = grid(*div)
        pos = lo+g*(hi-lo)
        forms = [transform(v, pos, g) for v in keys(bindings)]
        driver = head
        if tag.startswith(('White','Iris','Lash','Shut','Brow')) or tag in ('OverL','OverR'):
            driver = anchors['Eye'+tag[-1]]
        elif tag.startswith('Mouth'):
            driver = anchors['Mouth']
        return r.mesh(alias or tag,driver,bindings,forms,reg.page,reg.map(g),tri,clips)

    def state(i):
        return {FACE[i]:(0,1)}

    def show(i):
        return lambda v,pos,_: (v[FACE[i]],pos)

    # Keep the skin underneath cross-fades to avoid a transparent face.
    patch('Skin',{},lambda v,p,g:(1,p),(32,32))
    for i in range(1,nface):
        patch(f'Face{i}',state(i),show(i),(32,32))

    for side in 'LR':
        blink = f'ParamEye{side}Open'
        eyelid = state(0) | {blink:(0,.08,.19,.55,1)}
        bounds = regions['White'+side].source
        w,h = bounds[1]-bounds[0]
        line = bounds[0,1]+.73*h
        def opening(v, pos, _):
            a = v[blink]
            points = pos.copy()
            points[:,1] = line + (points[:,1]-line)*(.12+.88*a)
            return float(v[FACE[0]] and a>=.19),points

        mask = patch('White'+side,eyelid,opening,(14,9))
        def pupils(v, pos, _):
            xy = pos + [v['ParamEyeBallX']*w*.20,-v['ParamEyeBallY']*h*.24]
            return float(v[FACE[0]] and v[blink]>=.19),xy
        patch('Iris'+side, state(0) | {blink:(0,.08,.19,1),'ParamEyeBallX':(-1,0,1),
              'ParamEyeBallY':(-1,0,1)},pupils,(10,9),clips=(mask,))
        patch('Lash'+side,eyelid,opening,(14,9))
        patch('Shut'+side,eyelid,lambda v,p,g:(float(v[FACE[0]] and v[blink]<.19),p),(12,5))

    def brow(side, name):
        param = f'ParamBrow{side}Y'
        patch(name+side,state(0) | {param:(-1,0,1)},
              lambda v,p,g:(float(v[FACE[0]]),p-[0,v[param]*.035]))
    for side in 'LR':
        brow(side,'Brow')

    # Track the jaw in normal and expression poses. Manual vowel hotkeys
    # override just the mouth, leaving head tracking and eye movement intact.
    jaw_keys = (0,.035,.12,1)
    voice = {VISEME[0]:(0,1)}
    def mouth_shape(v,pos,g):
        tone = v[SMILE]
        q = pos.copy()
        q[:,0] += (g[:,0]-.5)*.013*tone
        q[:,1] -= (g[:,0]-.5)**2*.027*tone
        return q

    for i in range(nface):
        def shut(v,pos,g):
            visible = v[FACE[i]] and v[VISEME[0]] and v[JAW]<.12
            return float(visible),mouth_shape(v,pos,g)
        patch(f'Mouth{i}',state(i) | voice | {JAW:jaw_keys,SMILE:(-1,0,1)},shut,(8,4))
    mouth = regions['Mouth'+str(nface)].source
    def talking(v,pos,g):
        q = mouth_shape(v,pos,g)
        a = v[JAW]
        baseline = mouth[0,1]+(mouth[1,1]-mouth[0,1])*.27
        q[:,1] = baseline+(q[:,1]-baseline)*(.10+.90*a)
        return float(v[VISEME[0]] and a>=.12),q
    patch(f'Mouth{nface}',voice | {JAW:jaw_keys,SMILE:(-1,0,1)},talking,(10,6),alias='Speaking')
    for i in range(1,nmouth+1):
        patch(f'Mouth{nface+i-1}',{VISEME[i]:(0,1)},lambda v,p,g:(v[VISEME[i]],p))

    for d in meta['layers']:
        if d['front'] and not d['afterBrow']:
            add_layer(d)
    for side in 'LR':
        brow(side,'Over')
    for i in range(1,nface):
        patch(f'OverFace{i}',state(i),show(i),(20,3))
    for d in meta['layers']:
        if d['afterBrow']:
            add_layer(d)
    return r,textures
