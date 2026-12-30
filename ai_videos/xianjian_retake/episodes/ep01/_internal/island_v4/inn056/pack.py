from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn056')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn055_cut/preview.json')
src=Path(d['video'])
master=I/'inn054/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))

from tools.scene_review import Episode,Scene
E=P.parent
F=P/'ep01_inn056_inputs'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)
old=read(P/'ep01_inn053/preview.json')['seedance']

import shutil,copy,re
def sha(f):return hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
def save(f,x):f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
def orig(pattern):return read(next((E/'scenes/s2/groups').glob(pattern))/'generation.json')['refs']
a=orig('g2/renders/*614cc374');b=orig('g3/renders/*c1026b49')
h=[(name,Path(a[i]['src']),a[i]['sha256']) for i,name in enumerate(['李逍遥全身','逍遥近照','婶婶','苗人首领','蓝巾随从','青衣随从','客栈东廊','大堂','白店巾','婶婶声样'])]
h.append(('苗人首领声样',Path(b[-2]['src']),b[-2]['sha256']))
def refs(i):return [ (f['name'],Path(f['path']),f['sha256']) for f in old['groups'][i-1]['inputs']]
r=refs(7)
data=[
('s2_st5','S2 st4–5 · 迎客入房',3305,3408,5,[h[x] for x in (0,2,3,4,5,6,8,9)],
'左栏杆边蓝色是逍遥，粉色婶婶居中，深灰首领在右前，赭色蓝巾与青绿色青衣在他身后，右边是敞开的房门。',
'中广景五人同框，左侧栏杆和右边客房留在画里。婶婶转向客人，笑着侧身让路。首领停在右前，蓝巾先、青衣后从他身后入房，各进一次。婶婶收手转向逍遥，目光接上再停一拍。首领不说话，不插入他盯人的特写。',
[(.31,2.31,'婶婶','嘿，几位客官，里边请！')]),
('s2_st8','S2 st6–9 · 吩咐与包店',3408,3675,12,[h[x] for x in (0,2,3,6,8,9,10)],
'蓝色逍遥在左，粉色婶婶在两人之间偏左，深灰首领在右侧房门旁，随从已入房，廊上只有三人。',
'中广景略侧移，先接婶婶回身看逍遥。她说完就向廊深处走，绕过尽头转角再出画。首领趁她还在远处叫住人，逍遥抬眼，微微转身候着。让观众一直看见两人的反应和婶婶走远的过程。首领说完才停。楼下人声不断，脚步随距离渐弱。',
[(.08,2.84,'婶婶','逍遥，替我招呼着。我去备酒菜。'),(4.87,7.94,'苗人首领','小二。这间客栈，我们包了。'),(7.94,11.03,'苗人首领','除了老板、伙计，其余的人，都请出去。')]),
('s2_st21','S2 st21 · 谁挡住来路',4542,4622,4,r[4:7],
'绿块是坐在右柱石座左边的酒剑仙，人物和靴子全身入画。左侧是空着的堂内通道。',
'堂内正面全景。远处院子亮，近处铺着石板。醉客靠柱垂着头歇脚，一条腿自然伸向堂内来路，另一腿微屈，腰边挂着葫芦。开头就看清挡道的靴子、石地和身后的门槛。听见有人在堂里说话，眼皮微动，尚未回头。',[]),
('s2_st22','S2 st22 · 循声回头',4622,4673,4,r[4:7],
'绿块酒剑仙仍在右柱石座左侧，左前方的逍遥尚在画外。保持脚和肩背都在画内。',
'从堂内斜侧拍全身。先垂头，听见左前方脚步靠近，眼睛先看过去，慢半拍才跟着回头，带点笑。只转头，背和靴子不动。留住院子、门槛和石地的纵深。',[]),
('s3_st5','S3 st5–7 · 赖着不肯走',4976,5222,11,r[1:]+[refs(8)[-1]],
'蓝色逍遥在堂内左前，绿色酒剑仙在右后，坐在石地上，背靠右柱，脚在两人之间偏堂内。',
'稳定双人全景，脚下留足石板，保留两人完整身形。逍遥想走，醉客抬手叫住他，曲起一膝耍赖，伸出的那只靴子留在原处。逍遥回头，怕被婶婶听见，压低声音催他走，嘴上拒绝，脚步却停下。醉客看出他心软，仰头等着。不踢门槛，无木板敲击声。',
[(.76,4.82,'酒剑仙','哎呀，没酒喝我一步也走不动。你就行行好吧。'),(4.91,8.37,'李逍遥','不成，不成！给婶婶知道了，我准挨骂。你赶快走吧。')]),
('s3_st8','S3 st8–9 · 只讨一小口',5222,5349,6,r[1:],
'蓝色逍遥在左前，绿色酒剑仙在右后，仍然靠着同一根独立圆柱，门扇在柱后远处。',
'从左侧斜看双人中广景。逍遥已经停步回头看他。醉客仰脸，赔着笑捏出一小口的大小，手势留在胸前。能同时读到逍遥听着心软、想答应又忍住的神情。肩背始终贴着圆柱，柱子边缘和石座清楚可见。逍遥不说话，迟疑半拍再结束。',
[(.68,4.71,'酒剑仙','拜托嘛，小兄弟。我只要喝一小口就行了。')])]
def time(t):return f'{int(t//60):02d}:{t%60:05.2f}'
items=[];chapters=[];cues=[];groups=[];ranges=[];clips=[]
assert sha(src)==d['sha256']
pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(src),'-vn','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2)
t=0
for n,(key,title,l,u,secs,assets,pos,act,speech) in enumerate(data,1):
 gid=f'R{n:02}';place='hall' if n<=2 else 'porch'
 spacefile=W/(place+'.json');layout=W/(place+'.blend')
 cam=next(x for x in read(spacefile)['shots'] if x['shot']==key)
 space=dict(place='客栈二楼东廊' if n<=2 else '客栈正门',layout=layout.as_posix(),sha256=sha(layout),mode='image',purpose='camera-view',calibration=spacefile.as_posix(),calibrationSha256=sha(spacefile))
 base=R/gid;folder=base/'upload';folder.mkdir(parents=True,exist_ok=True)
 inputs=[];tags={};parts=[]
 for j,(name,path,digest) in enumerate([('机位位置图',W/'views'/(key+'.png'),cam['imageSha256'])]+assets):
  assert sha(path)==digest,path
  kind='audio' if name.endswith('声样') else 'image'
  k='音频' if kind=='audio' else '图片'
  tag='@'+k+str(1+sum(x['kind']==kind for x in inputs));tags[name]=tag
  dest=folder/f'{j+1:02}_{kind}{tag[-1]}{path.suffix}'
  shutil.copyfile(path,dest)
  role='机位位置图 · 只取空间位置和接触区域，色块不入画' if not j else ('只取说话音色' if kind=='audio' else ('只取建筑和场景美术' if name in ('院落 BG25','客栈东廊') else '只取身份与造型或道具形制'))
  row=dict(tag=tag,name=name,role=role,kind=kind,path=dest.as_posix(),sha256=digest,bytes=dest.stat().st_size)
  if kind=='image':
   from PIL import Image
   with Image.open(dest) as im:row.update(width=im.width,height=im.height)
  inputs.append(row)
  if j:parts.append(name+tag)
 pre='真人古装电影，清晨余杭客栈，16:9 横画幅，一条连续实拍，保持原生景别，不跳切，不推成人脸近景。@图片1 是位置图，只取空间位置、遮挡和接触关系。色块仅作识别，不进入成片，手脚表演、色彩和光线自然发挥。\n'+'，'.join(parts)+'。声样仅取音色。'
 if n<3:pre+='二楼长廊左栏杆右客房。白店巾搭在伙计右肩。'
 else:pre+='从堂内看向院子。右侧独立圆木柱 P1 下有石座，带铁环的门扇敞在柱后，柱子和门扇之间留空隙。老人坐地，肩背贴柱，葫芦系在腰边。地面绿色小椭圆只标靴子落点。靴尖朝堂内左前方，始终在门槛内侧石地，不搭木槛，不伸向院子。'
 suf='\n'.join([f'{a:.2f}秒 {who}「{line}」' for a,_,who,line in speech])
 suf+=(('\n只说指定台词各一次，听者闭口。' if speech else '无对白，醉客闭口，只留自然环境声。')+'余时留给自然反应，无配乐、字幕、水印或示意图形。')
 pre=pre.replace('。声样仅取音色。','。') if not speech else pre
 stage=dict(key=key,view='@图片1',camera=cam['camera'],contacts=cam['contacts'],positions=pos)
 text='@图片1　'+pos+act
 prompt=base/'prompt.txt';prompt.write_bytes(('\n'.join([pre,text,suf])).encode())
 groups.append(dict(id=gid,title=title,seconds=secs,prefix=pre,suffix=suf,shots=[dict(item=n,text=text,staging=stage)],inputs=inputs,promptPath=prompt.as_posix(),promptSha256=sha(prompt),space=space))
 scene,shot=key.split('_');dt=(u-l)/24
 if not chapters or chapters[-1]['id']!=scene:chapters.append(dict(id=scene,title='S2 · 客栈来客' if scene=='s2' else 'S3 · 门槛上的醉汉',t=t))
 items.append(dict(title=title,detail=act,chapter=scene,shot=shot,key=key,t=t,end=t+dt,badge=f'055 {time(l/24)}–{time(u/24)} · 取 {dt:.2f} 秒',sourceFrame=[l,u],image=inputs[0]['path'],flag='pending',note=pos+(' 审听保留逍遥原反应的 2.25 秒，实剪先取醉客 1.08 秒。' if n==3 else ''),subtitle=' '.join(z[-1] for z in speech) if speech else ('婶婶画外音沿用原轨' if n==3 else '脚步声')))
 for a,b,who,line in speech:cues.append(dict(t=t+a,end=t+b,text=line,who=who))
 if n==3:cues.append(dict(t=t,end=t+1.69,text='别耽误咱们做生意。',who='婶婶（原声延续）'))
 clips.append(pcm[l*2000:u*2000].copy());ranges.append([l,u]);t+=dt
for i in range(1,len(clips)):
 if ranges[i-1][-1]!=ranges[i][0]:
  clips[i-1][-240:]*=np.linspace(1,0,240)[:,None];clips[i][:240]*=np.linspace(0,1,240)[:,None]
audio=R/'screen.m4a'
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','aac','-b:a','256k',str(audio)],input=np.vstack(clips).tobytes(),check=True)
q=dict(title='EP1 · 客栈重拍 056 · 六条待审',tagline='原景别重拍计划 · 位置图配 055 原声节选 · 未提交',lang='zh',duration=t,items=items,chapters=chapters,cues=cues,audio=audio.as_posix(),sha256=sha(audio),source=dict(path=src.as_posix(),sha256=d['sha256'],ranges=ranges,fps=24),seedance=dict(cutSha256=sha(audio),model='Seedance 2.5',format='16:9 · 720p · 每条一个连续镜头',groups=groups))
save(F/'audio_preview.json',q)
print(sha(F/'audio_preview.json'),sha(audio),sum(g['seconds']for g in groups),t)

