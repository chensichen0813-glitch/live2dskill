"""Export a prepared Keshin2D character to OBS and/or VTube Studio, offline.

From the patched Keshin2D directory:
    python -I -B path/to/export_studio.py xia NEW_DIRECTORY --target both
"""
import argparse
from html import escape
import json
from pathlib import Path
import re
from shutil import copyfile
import sys
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ID = re.compile(r'[A-Za-z0-9_-]{1,64}')


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def project_file(root, relative):
    f = (root/relative).resolve(strict=True)
    if not f.is_file() or not f.is_relative_to(root):
        raise ValueError(f'Not a project file: {relative}')
    return f


def scene_collection(model, url):
    # A single browser source, no desktop, global audio devices, or stream keys.
    label = 'Keshin2D '+model
    uid = str(uuid4())
    browser = {'name':label,'uuid':uid,'id':'browser_source','versioned_id':'browser_source',
               'settings':{'url':url,'is_local_file':False,'width':1080,'height':1080,
                           'fps_custom':True,'fps':60,'shutdown':False,
                           'css':'body { margin: 0; background: transparent; overflow: hidden; }'}}
    name = 'Avatar - '+model
    item = {'name':label,'source_uuid':uid,'id':1,'visible':True,'locked':False,'align':0,
            'pos':{'x':960.,'y':540.},'scale':{'x':1.,'y':1.},
            'pos_rel':{'x':0.,'y':0.},'scale_rel':{'x':1.,'y':1.},'scale_ref':{'x':1920.,'y':1080.}}
    scene = {'name':name,'uuid':str(uuid4()),'id':'scene','versioned_id':'scene',
             'settings':{'id_counter':1,'items':[item]}}
    return {'name':label, 'current_scene':name,'current_program_scene':name,
            'scene_order':[{'name':name}],'sources':[browser,scene],
            'groups':[],'transitions':[],'transition_duration':300}


def export_obs(root, folder, model, spec, port, lang):
    folder.mkdir()
    md = 'models/'+model+'/'
    files = ['LICENSE','THIRD_PARTY_NOTICES.md','LICENSES/Apache-2.0.txt','tools/serve.py',
             'index.html','remote.html',md+'model.json']
    files += ['js/'+s+'.js' for s in
              ('avatar','clip','hands','keyshape','liplook','lipsync','toon','twin','locale','locale-en')]
    for layer in spec['layers']:
        # An export must never pull a path outside the selected character.
        name = layer['src']
        if not re.fullmatch(r'[A-Za-z0-9_.-]+\.png',name):
            raise ValueError(f'Invalid layer filename: {name}')
        files.append(md+'parts/'+name)
    vendor = 'vendor/mediapipe/'
    manifest = vendor+'SHASUMS256.txt'
    files.append(manifest)
    for row in project_file(root,manifest).read_text(encoding='utf-8').splitlines():
        if not row.strip():
            continue
        _, asset = row.split(maxsplit=1)
        if not re.fullmatch(r'[\w./-]+',asset) or '..' in asset.split('/') or asset.startswith('/'):
            raise ValueError('Invalid dependency path')
        files.append(vendor+asset)
    for relative in sorted(set(files)):
        src = project_file(root,relative)
        dst = folder/relative
        dst.parent.mkdir(parents=True,exist_ok=True)
        copyfile(src,dst)
    copyfile(HERE.parent/'assets/live2dskill.LICENSE',folder/'LICENSES/live2dskill.LICENSE')
    presets = json.loads((HERE.parent/'assets/presets.json').read_text(encoding='utf-8'))
    buttons = [p for p in presets if not p.get('key') or p['name'] in spec.get('expr',{})]
    write_json(folder/md/'presets.json',buttons)
    write_json(folder/'models/index.json',{'models':[{'name':model,'label':model}]})
    base = 'http://127.0.0.1:'+str(port)+'/'
    query = 'ui=0&bg=transparent&cue=1&hair=1&neckJoin=1&lang='+lang
    url = f'{base}index.html?model={model}&{query}'
    remote = f'{base}remote.html?studio=1&model={model}&lang={lang}'
    write_json(folder/'OBS-Scene.json',scene_collection(model,url))
    (folder/'OBS-URL.txt').write_text(url+'\n',encoding='ascii')
    # Both launchers use the upstream Python discovery. Do not inherit its
    # default kurage02: this archive contains the selected character only.
    launcher = project_file(root, 'start.bat').read_bytes()
    call = b'%PY% tools\\serve.py %*'
    if launcher.count(call) != 1:
        raise ValueError('Unsupported Keshin2D launcher version')
    for filename, options in [('Start-OBS.bat', f'--no-browser --query "{query}"'),
                              ('start.bat', f'--query "hair=1&neckJoin=1&lang={lang}"')]:
        run = f'%PY% -I -B -X utf8 tools\\serve.py --model {model} --port {port} {options} %*'
        (folder/filename).write_bytes(launcher.replace(call,run.encode('ascii')))
    (folder/'Controls.html').write_text(
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        f'<meta http-equiv="refresh" content="0;url={escape(remote)}">'
        f'<title>{model} · Controls</title><a href="{escape(remote)}">Open controls / 打开遥控器</a>',
        encoding='utf-8')
    (folder/'START-HERE.txt').write_text(
        f'Keshin2D / {model}\n\n'
        '单独预览角色用 start.bat。接入 OBS 时请按以下步骤操作：\n'
        '1. 解压后双击 Start-OBS.bat，保持窗口打开。需要 Python 3.8+。\n'
        '2. OBS → 来源 → ＋ → 浏览器，关闭“本地文件”，把 OBS-URL.txt 中的链接粘入 URL。\n'
        '   推荐画布 1080×1080、自定义 60 fps。也可在“场景集合 → 导入”选择 OBS-Scene.json 作为独立集合。\n'
        '3. 双击 Controls.html 换表情。这个页面只是遥控器，请勿将它添加到画面中。\n'
        '4. 端口被占用时，以启动窗口打印的角色和遥控器网址为准，或用 --port 重新导出。Ctrl+C 停止服务。\n\n'
        'For a standalone preview, use start.bat. For OBS, follow these steps:\n'
        'Unzip, run Start-OBS.bat on Windows (Python 3.8+) and keep its window open.\n'
        'Add a Browser Source in OBS. Leave Local file off and paste OBS-URL.txt into URL.\n'
        'Use 1080 × 1080, custom 60 fps, or import OBS-Scene.json as a separate scene collection.\n'
        'Open Controls.html separately. If the port changed, use the URLs printed by the launcher.\n'
        'To stop, press Ctrl+C in the launcher. Other platforms can run:\n'
        f'python3 tools/serve.py --no-browser --model {model} --port {port} --query "{query}"\n\n'
        f'OBS: {url}\nControls: {remote}\n', encoding='utf-8')
    return {'url':url,'controls':remote,'buttons':len(buttons)}


def package(folder, archive, notices):
    for f in notices:
        if not f.is_file() or f.suffix.lower() not in ('.txt','.md') or (folder/f.name).exists():
            raise ValueError('Choose a distinct credit or license file: '+str(f))
        copyfile(f,folder/f.name)
    with ZipFile(archive,'x',ZIP_DEFLATED,compresslevel=4) as z:
        for p in sorted(folder.rglob('*')):
            if p.is_file():
                z.write(p, p.relative_to(folder.parent).as_posix())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model',help='Keshin2D character ID')
    p.add_argument('output',type=Path,help='A new output directory outside the source repository')
    p.add_argument('--target',choices=('both','obs','vts'),default='both')
    p.add_argument('--name',help='VTube Studio folder and file stem, ASCII letters, digits, _ or -')
    p.add_argument('--port',type=int,default=18770,help='Preferred OBS port')
    p.add_argument('--lang',choices=('zh-CN','en','ja'),default='zh-CN')
    p.add_argument('--notice',type=Path,action='append',default=[],help='Copy a character credit/license text file into each package')
    args=p.parse_args()
    model = args.model
    name = args.name or model[:55]+'_Keshin2D'
    if (not ID.fullmatch(model) or not ID.fullmatch(name) or not 1024 <= args.port <= 65515
            or re.fullmatch(r'(?i:con|prn|aux|nul|com[1-9]|lpt[1-9])',name)):
        p.error('Use an ASCII model ID, short model name and port 1024..65515.')
    root, out = Path.cwd().resolve(), args.output.resolve()
    if out.exists() or out.is_relative_to(root):
        p.error('Choose a new directory outside the Keshin2D project.')
    spec = json.loads(project_file(root,'models/'+model+'/model.json').read_text(encoding='utf-8'))
    if not spec.get('layers'):
        p.error('Empty model. Run pipeline.py model first.')
    out.mkdir(parents=True)
    report = {}
    if args.target in ('obs','both'):
        folder = out/('OBS-'+model)
        report['obs'] = export_obs(root,folder,model,spec,args.port,args.lang)
        package(folder,out/(model+'-OBS.zip'),args.notice)
        print('OBS:',folder,flush=True)
    if args.target in ('vts','both'):
        # Keep the OBS-only path independent of Node, NumPy, Pillow and a GPU.
        sys.path.insert(0,str(HERE))
        from vtube import export_vts
        folder = out/'Live2DModels'/name
        folder.mkdir(parents=True)
        report['vts'] = export_vts(model,folder,name)
        package(folder,out/(model+'-VTubeStudio.zip'),args.notice)
        print('VTube Studio:',folder,flush=True)
    write_json(out/'export.json',report)


if __name__ == '__main__':
    main()
