from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn070')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn056_cut/preview.json')
src=Path(d['video'])
master=I/'inn056/mix.wav'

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
F=P/'ep01_inn070_bg'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)

import shutil,copy,re
def sha(f):return hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
def save(f,x):f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups']
from tools import video_review as vr
from tools.preview_handoff import check
A=F/'audio_preview.json'
U=I/'inn056';V=I/'inn067'
def raw(k):return (V if k.startswith('P') else U)/k/'original.mp4'

from PIL import Image
assert sha(src)==d['sha256'] and d['editVersion']=='36f8abb1e6f8'
sfile=W/'porch.json'
cal=read(sfile)
groups=[];items=[];cues=[];ranges=[]
shots=[
 ('BG01',4976,5222,11,'S3 st5–7 · 赖着不肯走',
 '从堂内稍高处向右柱斜看，双人全景，留足脚下石板。蓝色李逍遥站在左前，绿色酒剑仙坐在右后，肩背抵着右柱左侧。',
 '逍遥转身想走。酒剑仙仰起脸央求，语气带点赖皮。逍遥怕婶婶听见，压低声音连说两声不成。他嘴上催人走，脚却停在原处，最后回头望向醉客。留一点迟疑。',
 [(.22,4.7,'酒剑仙','哎呀，没酒喝我一步也走不动。你就行行好吧。'),(5.27,8.68,'李逍遥','不成，不成！给婶婶知道了，我准挨骂。你赶快走吧。')]),
 ('BG02',5222,5349,6,'S3 st8–9 · 只讨一小口',
 '堂内较低的偏正面双人中广景。蓝色李逍遥仍站在左前，绿色酒剑仙仍坐在右后，肩背抵着右柱左侧。',
 '逍遥已经停步，正回头看着酒剑仙。酒剑仙仰脸赔笑，拇指和食指比出只要一小口的意思。逍遥不说话，嘴角松了松，犹豫着没走。保留两人全身和柱脚。',
 [(.72,4.88,'酒剑仙','拜托嘛，小兄弟。我只要喝一小口就行了。')])]
for n,(gid,l,u,secs,title,pos,act,speech) in enumerate(shots,1):
 cam=cal['shots'][n-1];key=cam['shot']
 base=R/gid;folder=base/'upload';folder.mkdir(parents=True,exist_ok=True)
 orig=old[n+3]['inputs'];inputs=[]
 for j,x in enumerate(orig):
  path=Path(x['path']);role=x['role'];name=x['name']
  if j==0:
   path=W/'views'/(key+'.png');assert sha(path)==cam['imageSha256']
   role='机位位置图 · 只取机位、相对位置、坐站、遮挡和接触，色块不入画'
  elif name=='院落 BG25':
   path=W/(key+'.png');role='场景主图 · 本镜同机位空景，保持建筑轮廓、落点、尺度、材质与遮挡';name='客栈门内 · '+key+' 背景'
  else:assert sha(path)==x['sha256']
  dest=folder/f"{j+1:02}_{x['kind']}{x['tag'][-1]}{path.suffix}"
  shutil.copyfile(path,dest)
  row=dict(x,name=name,role=role,path=dest.as_posix(),sha256=sha(dest),bytes=dest.stat().st_size)
  if x['kind']=='image':
   with Image.open(dest) as im:row.update(width=im.width,height=im.height)
  inputs.append(row)
 shared=dict(tag='@图片7',layoutSha256=cal['layoutSha256'],view=cam['camera'],views={r['camera']:r['backgroundSha256'] for r in cal['shots']},anchors=cal['anchors'],wide=dict(path=(W/'wide.png').as_posix()))
 space=dict(place='客栈正门',layout=(W/'porch.blend').as_posix(),sha256=cal['layoutSha256'],mode='image',purpose='camera-view',calibration=sfile.as_posix(),calibrationSha256=sha(sfile),master=shared)
 pre=('真人古装电影，清晨余杭客栈。16:9，稳定连续一镜。@图片7 是本镜头同机位实景背景，按此取景，保留柱子与方石座、木门及门槛的投影位置、透视和遮挡。两扇木门朝院子打开，各一枚铁环。右柱立在堂内，柱与后方敞开的门扇之间看得见一线院子。'
      '@图片1 是本镜位置图，只取机位、景别、遮挡、坐站与人物相对位置。绿色折形是一个始终坐地的人，蓝色是站立的人。色块只分辨身份，画面中不出现色块或标记。手脚表演、色彩和光线自然发挥。'
      '李逍遥造型@图片2、面容@图片3、肩上店巾@图片4。酒剑仙造型@图片5、腰边葫芦@图片6。酒剑仙刚喝过一点酒，双颊和鼻尖仅隐约透一层血色，保留自然肤色和皮肤纹理，眼神稍松，神志清楚。'
      '两人都在室内石板上，木槛横在两人和石座后面。酒剑仙从头到尾坐在地上，臀部贴石板，肩背靠住右柱，双腿朝堂内左前，头顶低于逍遥胸口。逍遥轻步，石板上没有木头声。右柱柱径约为石座宽的八成，石座轮廓清楚。'
      '酒剑仙声线@音频1'+('，李逍遥声线@音频2' if n==1 else '')+'，声样只取音色。')
 stage=dict(key=key,view='@图片1',camera=cam['camera'],contacts=cam['contacts'],positions=pos)
 text='@图片1　'+pos+act
 suf='\n'.join(f'{a:.2f}秒 {who}「{line}」'for a,b,who,line in speech)+'\n台词各说一次，听者闭口。只保留对白和自然环境声，不加字幕或音乐。'
 prompt=base/'prompt.txt';prompt.write_bytes('\n'.join([pre,text,suf]).encode())
 groups.append(dict(id=gid,title=title,seconds=secs,prefix=pre,suffix=suf,shots=[dict(item=n,text=text,staging=stage)],inputs=inputs,promptPath=prompt.as_posix(),promptSha256=sha(prompt),space=space))
 t=(l-4976)/24
 items.append(dict(title=title,detail=act,chapter='s3',shot=key.split('_')[-1],key=key,t=t,end=(u-4976)/24,badge=f'056 第 {l}–{u-1} 帧',sourceFrame=[l,u],image=inputs[0]['path'],flag='pending',note=pos,subtitle=' '.join(z[-1]for z in speech)))
 for a,b,who,line in speech:cues.append(dict(t=t+a,end=t+b,text=line,who=who))
 ranges.append([l,u])
audio=R/'screen.m4a'
sp.run(['ffmpeg','-v','error','-y','-i',str(src),'-vn','-af','atrim=start_sample=9952000:end_sample=10698000,asetpts=PTS-STARTPTS','-c:a','aac','-b:a','256k',str(audio)],check=True)
q=dict(title='EP1 · 070 客栈 · 按机位派生背景 · 未出片',tagline='位置图配 056 原声节选，点「Seedance 镜头与参考」查看每镜背景 @图片7',lang='zh',duration=373/24,items=items,chapters=[dict(id='s3',title='S3 · 讨酒',t=0)],cues=cues,audio=audio.as_posix(),sha256=sha(audio),source=dict(path=src.as_posix(),sha256=d['sha256'],ranges=ranges,fps=24),seedance=dict(cutSha256=sha(audio),model='Seedance 2.5',format='16:9 · 720p · 每条一个连续镜头',groups=groups))
save(A,q);print(check(q,spatial=True),sha(A))

