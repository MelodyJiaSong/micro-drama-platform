from pathlib import Path
import json,sys,hashlib,subprocess as sp
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];p=d/'previews';q=p/'ep03_sign141';u=q/'_internal/Peach141/upload';u.mkdir(parents=True,exist_ok=True)
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
def read(f):return json.loads(f.read_text('utf8'))
def dump(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def call(*a):sp.run(['ffmpeg','-v','error','-nostdin','-y',*a],check=True)
a=read(p/'ep03_peach141/preview.json')
vid=q/'stone.mp4'
if not vid.exists():call('-i',a['video'],'-t','7','-c:v','libx264','-crf','15','-preset','veryfast','-c:a','aac','-b:a','224k','-movflags','+faststart',vid)
audio=q/'read.wav'
if not audio.exists():call('-i',vid,'-vn','-ar','48000',audio)
old=read(w.parent/'lotus_take115/S38-G01/manifest.json')['inputs']
reg=d/'_internal/reference_use.json';prior=reg.read_bytes();policy=json.loads(prior)
# Each original spatial view inspected separately against camera and blocking.
locked={2:'bd6da22f050424443f0492a4c17efad208fed01252c3083781c99198f5128e43',4:'0650c99bbd6b2225dae7da79bdd315a496f997c59d003213e1f41afe04c88a24',5:'28e44d8175b5cda945ee99412cfaecd37c7711f884db8dee263a9cb0c40529da'}
for k,h in locked.items():
 assert sha(w/('bridge.png' if k==2 else f'letter{k}.png' if k!=5 else 'layout5.png'))==h and h not in policy['review']
 policy['allowed'].setdefault(h,['layout'])
if policy!=json.loads(prior):
 assert reg.read_bytes()==prior
 tmp=w/'registered.tmp';dump(tmp,policy);tmp.replace(reg)
files=[]
def bind(f,name,role,purpose):
 h=sha(f);typ='image' if purpose else 'audio'
 if purpose:assert purpose in policy['allowed'][h] and h not in policy['review']
 num=1+sum(x['kind']==typ for x in files);path=u/(typ+str(num)+f.suffix)
 path.write_bytes(f.read_bytes())
 c=dict(tag=('@图片' if purpose else '@音频')+str(num),kind=typ,path=path.as_posix(),name=name,role=role,sha256=h,bytes=path.stat().st_size)
 if purpose:
  with Image.open(f) as im:c.update(width=im.width,height=im.height,referenceUse='generation-reference',purpose=purpose)
 else:c.update(seconds=6.08)
 files.append(c)
for row,role,purpose in zip(old[:4],['浅麻短衫与高马尾','只取五官与发束','右胯行囊','只取刀鞘外观，佩刀全程入鞘'],['identity','identity','prop','prop']):
 assert sha(row['path'])==row['sha256'];bind(Path(row['path']),row['name'].replace('灰麻','棕麻'),role,purpose)
plate=d.parents[1]/'2_世界观人设/background/xianling/palace_v3/willow/views/island/peach1.png'
bind(plate,'桃林石径','场景主图 · 晨光、树桩、岸边石径与水面','plate')
for k in [2,4,5]:bind(w/('bridge.png' if k==2 else f'letter{k}.png' if k!=5 else 'layout5.png'),f'桥头 ST{k}','位置图 · 只取人物、刻字面与桥头的相对位置','layout')
bind(Path(old[-1]['path']),'李逍遥声样','只取声线','')
layout=w/'Peach141.blend';h=sha(layout)
master=dict(tag='@图片5',view='桃林',views={'桃林':sha(plate)},layoutSha256=h,anchors=['临水老树桩','桃树','湖岸石径','远桥'])
space=dict(place='仙灵岛桃林桥头',mode='image',purpose='positions-only',layout=layout.as_posix(),sha256=h,master=master)
prefix='横屏真人古装电影，雨后晨光。@图片1 是李逍遥的衣装与发束，@图片2 是脸，高马尾，浅麻短衫，深褐护腕。@图片3 棕麻包贴右胯，@图片4 长刀收在左腰鞘内。@图片5 定桃树、石径、水面与老树桩的实景质感。位置图只取位置，表演和材质以真人实景为准。@音频1 仅取青年音色。'
suffix='同一块天然青石，竖排阴刻朱砂字，自上而下仅四字「仙灵洞天」，末字为天。手、袖口、栏柱全程避开字列。碑面迎着桥上来人。刻痕内有旧红砂，石沿有细苔。真人皮肤、织物、湿石的细节清楚。每一景直接用光学镜头取景，全幅正常比例。无数字变焦、无字幕、无旁白、无配乐。'
spec=[('青年在左，青石在右，两者都在小桥尽头。','略俯的肩后中景，沿跑势收步，目光先落在迎向他的刻字面，右手落在石沿左侧，离字列留一字宽，近桥栏柱在字列以外。'),('摄影机在逍遥右肩后，肩和手都留在画面左缘。','切近，四个朱字清晰完整地同时入画。青年低声辨读「仙灵洞天？」语尾略扬。手指不挡字。'),('逍遥留在桥头，青石在他面前画右。','切侧面，听到风吹桃枝的轻响，他收回手，先用眼睛寻声，随后抬头转向花径。')]
items=a['items'][:3];shots=[]
for j,(x,(pos,act))in enumerate(zip(items,spec)):
 x.update(note=pos,detail=act,badge='补拍走位',referenceUse='preview-only')
 tag='@图片'+str(6+j)
 shots.append(dict(item=j+1,text=f"{x['t']:.2f}–{x['end']:.2f}秒 {tag} {pos}{act}",staging=dict(key=x['key'],view=tag,positions=pos,contacts={'逍遥':'桥头石面'},changes={})))
prompt=u.parent/'prompt.txt';prompt.write_bytes('\n'.join([prefix,*[x['text']for x in shots],suffix]).encode())
group=dict(id='Peach141',title='桥头收步、读碑与转身',seconds=7,prefix=prefix,suffix=suffix,promptPath=prompt.as_posix(),promptSha256=sha(prompt),shots=shots,inputs=files,space=space)
for target,media,field in [('preview.json',vid,'video'),('audio_preview.json',audio,'audio')]:
 plan=dict(cutSha256=sha(media),model='Seedance 2.5',format='16:9 · 720p · 7 秒',groups=[group])
 z=dict(title='桥头读碑 · 7 秒补拍方案',version=3,lang='zh',part='ep03',duration=7,tagline='Blender 走位参考，沿用原对白。尚未补拍。',items=items,chapters=[dict(t=0,id='s38',title='仙灵洞天')],sha256=sha(media),seedance=plan)
 z[field]=media.as_posix()
 if field=='audio':
  for n,x in enumerate(items):x.update(image=files[n+5]['path'],referenceUse='generation-reference')
  z.update(kind='storyboard',cues=[dict(t=2.54,end=4.54,text='仙灵洞天？')])
 vu=VisualUsage(Path.cwd(),(q/target).resolve(),z)
 for f in files:
  if f['kind']=='image':vu.files[f['path']].update(referenceUse='generation-reference',purpose=f['purpose'])
 plan['visualUsage']=vu.files;dump(q/target,z);vu.register_previews();VisualUsage(Path.cwd(),(q/target).resolve(),z).check()
 print(target,z['sha256'])




