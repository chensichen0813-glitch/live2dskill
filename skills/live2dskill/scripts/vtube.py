"""VTube Studio runtime bundle. No Cubism SDK, character data or host settings shipped."""
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image
from rigging import build_rig, FACE, VISEME

HERE = Path(__file__).resolve().parent
ROSTER = json.loads((HERE.parent/'assets/presets.json').read_text(encoding='utf-8'))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def motion():
    """An optional silent tracking demonstration, never forced over a webcam."""
    tracks = {
        'ParamAngleX': [(0,0),(.6,6),(1.3,24),(1.8,26),(2.6,0),(3.5,-23),(4,-25),(5,0),(6,0)],
        'ParamAngleY': [(0,0),(1.3,12),(2.3,-5),(3.3,-12),(4.5,6),(5.2,0),(6,0)],
        'ParamAngleZ': [(0,0),(1.5,-11),(2.4,0),(3.8,12),(4.5,7),(5.1,-4),(6,0)],
        'ParamBodyAngleX': [(0,0),(1.7,12),(2.55,0),(4,-12),(5.3,0),(6,0)],
        'ParamEyeBallX': [(0,0),(.45,.8),(1.1,.35),(2.1,-.5),(3.1,-.8),(4.15,.3),(5.2,0),(6,0)],
        'ParamEyeBallY': [(0,0),(1,.45),(2.7,-.35),(4,.12),(6,0)],
        'ParamMouthOpenY': [(0,0),(.5,0),(.7,.85),(1,.2),(1.2,.5),(1.4,0),(2,0),(2.22,.72),
                            (2.4,.2),(2.55,.8),(2.7,0),(4.7,0),(5,.62),(5.25,0),(6,0)],
        'ParamMouthForm': [(0,0),(.6,.75),(1.5,.3),(2.4,.55),(3.8,0),(4.7,.8),(5.4,.7),(6,0)],
        'ParamBreath': [(0,.5),(1.5,1),(4.5,0),(6,.5)],
    }
    blink = [(0,1),(.2,1),(.29,0),(.34,0),(.48,1),(2.7,1),(2.78,0),(2.91,1)]
    tracks['ParamEyeLOpen'] = blink+[(4.6,1),(4.75,0),(5.1,0),(5.28,1),(6,1)]
    tracks['ParamEyeROpen'] = blink+[(6,1)]
    curves = []
    for key, pts in tracks.items():
        segments = list(pts[0])
        for t, value in pts[1:]:
            segments.extend((0,t,value))
        curves.append({'Target':'Parameter','Id':key,'Segments':segments})
    count = sum(map(len,tracks.values()))
    return {'Version':3,'Meta':{'Duration':6,'Fps':60,'Loop':False,'AreBeziersRestricted':True,
            'CurveCount':len(tracks),'TotalSegmentCount':count-len(tracks),'TotalPointCount':count,
            'UserDataCount':0,'TotalUserDataSize':0,'FadeInTime':.15,'FadeOutTime':.15},'Curves':curves}


def physics(params):
    outputs = [p for p in ('ParamHairBack','ParamHairFront') if p in params]
    norm = lambda radius: {'Minimum':-radius,'Maximum':radius,'Default':0}
    xy = lambda x,y: {'X':x,'Y':y}
    settings = []
    for i, out in enumerate(outputs):
        length = 11 if out.endswith('Back') else 7
        settings.append({
            'Id':'PhysicsSetting'+str(i+1),
            'Input':[{'Source':{'Target':'Parameter','Id':p},'Weight':w,'Type':kind,'Reflect':False}
                     for p,w,kind in [('ParamAngleX',65,'X'),('ParamAngleZ',35,'Angle')]],
            'Output':[{'Destination':{'Target':'Parameter','Id':out},'VertexIndex':1,
                       'Scale':1.6,'Weight':100,'Type':'Angle','Reflect':False}],
            'Vertices':[{'Position':xy(0,0),'Mobility':1,'Delay':1,'Acceleration':1,'Radius':0},
                        {'Position':xy(0,length),'Mobility':.78,'Delay':.26,'Acceleration':1.24,'Radius':length}],
            'Normalization':{'Position':norm(6),'Angle':norm(22)}
        })
    n = len(settings)
    return {'Version':3,'Meta':{'PhysicsSettingCount':n,'TotalInputCount':2*n,'TotalOutputCount':n,
            'VertexCount':2*n,'Fps':60,'EffectiveForces':{'Gravity':xy(0,-1),'Wind':xy(0,0)},
            'PhysicsDictionary':[{'Id':s['Id'],'Name':p} for p,s in zip(outputs,settings)]},
            'PhysicsSettings':settings}


def export_samples(samples, folder, name):
    rig, textures = build_rig(samples,folder,name,ROSTER)
    moc = name+'.moc3'
    (folder/moc).write_bytes(rig.encode())
    with Image.open(samples/'reference.png') as ref:
        rect = ref.getbbox()
        if rect is None:
            raise ValueError('Empty reference render')
        icon = ref.crop(rect)
        icon.thumbnail((500,500),Image.Resampling.LANCZOS)
        cover = Image.new('RGBA',(512,512))
        cover.paste(icon,((512-icon.width)//2,(512-icon.height)//2))
        cover.save(folder/'icon.png')

    (folder/'expressions').mkdir()
    (folder/'motions').mkdir()
    refs = {'Moc':moc,'Textures':textures,'DisplayInfo':name+'.cdi3.json','Expressions':[],
            'Motions':{'Demo':[{'File':'motions/Hello.motion3.json','FadeInTime':.15,'FadeOutTime':.15}]}}
    titles = {}
    for i,p in enumerate(ROSTER):
        which = i if i<len(FACE) else i-len(FACE)+1
        group = FACE if i<len(FACE) else VISEME
        label = f'{i+1:02}_{p["id"]}'
        titles[group[which]] = label.replace('_',' ')
        # One-hot weights prevent the host's hotkey fades from passing through
        # unrelated expressions. The neutral preset also releases manual lips.
        weights = {k:int(j==which) for j,k in enumerate(group)}
        if i==0:
            weights.update({k:int(j==0) for j,k in enumerate(VISEME)})
        filename = f'expressions/{label}.exp3.json'
        save(folder/filename,{'Type':'Live2D Expression','FadeInTime':.12,'FadeOutTime':.12,
             'Parameters':[{'Id':k,'Value':v,'Blend':'Overwrite'} for k,v in weights.items()]})
        refs['Expressions'].append({'Name':label,'File':filename})
    titles[VISEME[0]] = 'Live lip sync'
    save(folder/'motions/Hello.motion3.json',motion())
    phys = physics(rig.parameters)
    if phys['PhysicsSettings']:
        refs['Physics'] = name+'.physics3.json'
        save(folder/refs['Physics'],phys)
    save(folder/refs['DisplayInfo'],{
        'Version':3,'Parameters':[{'Id':p,'GroupId':'','Name':titles.get(p,p.removeprefix('Param'))}
                                 for p in rig.parameters],
        'ParameterGroups':[],'Parts':[{'Id':'PartRoot','Name':name}]})
    save(folder/(name+'.model3.json'),{'Version':3, 'FileReferences':refs,
         'Groups':[{'Target':'Parameter','Name':'EyeBlink','Ids':['ParamEyeLOpen','ParamEyeROpen']},
                   {'Target':'Parameter','Name':'LipSync','Ids':['ParamMouthOpenY']}],
         'HitAreas':[]})
    (folder/'START-HERE.txt').write_text(
        'Steam > VTube Studio > Live2DModels\n'
        f'Copy the entire {name} folder into Live2DModels. Keep the original subfolders.\n'
        'Choose this model and run Auto-Setup. Leave the camera off to try a Play Animation hotkey:\n'
        'motions/Hello.motion3.json is a silent six-second turn, blink and lip test.\n'
        'Select Set/Unset Expression for expressions/*.exp3.json. Use one face and one mouth at a time.\n'
        'Clear expressions to return to eye tracking and live lip sync. Fixed facial presets override eyes/brows.\n\n'
        f'把整个 {name} 文件夹复制到 Live2DModels，保留子目录。选中角色，执行自动设置。\n'
        '免摄像头试播：给“播放动画”绑定 motions/Hello.motion3.json，观察转头、眨眼和口型。\n'
        '给“开启/关闭表情”绑定下方文件，一次启用一种表情和一个口型。表情预设固定眉眼，口型预设接管嘴形。\n'
        '清除表情可恢复实时眨眼、视线和口型。此包是运行模型，未包含 Cubism 编辑工程。\n\n' +
        '\n'.join(f'{e["Name"]}  {p["label"]}' for e,p in zip(refs['Expressions'],ROSTER))+'\n',
        encoding='utf-8')
    return {'meshes':len(rig.meshes),'warps':len(rig.warps),'parameters':len(rig.parameters),
            'expressions':len(refs['Expressions']),'textures':len(textures)}


def export_vts(model, folder, name):
    with tempfile.TemporaryDirectory(prefix='keshin-sample-',dir=folder.parent) as tmp:
        source = Path(tmp)/'poses'
        subprocess.run(['node',str(HERE/'sample.mjs'),model,str(source)],check=True)
        return export_samples(source,folder,name)
