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

from copy import deepcopy
import shutil
V=W/'motion'
M=P/'ep01_inn056_blender'
M.mkdir(exist_ok=True)
A=F/'audio_preview.json'
q=read(A)
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
assert sha(A)=='42c269e6f60c5551aa17dad310bd5a447dc12b88cc0a131af42f3bd4b656ebee'

from math import floor
def ts(t):
 x=int(t*100+.0001)
 return f'{x//360000}:{x//6000%60:02d}:{x//100%60:02d}.{x%100:02d}'
intro=(I/'inn046/one.ass').read_text(encoding='utf8').split('Dialogue:')[0].replace('PlayResY: 720','PlayResY: 826')
intro=intro.replace('[Events]',"""Style: Info,Microsoft YaHei,30,&H00FDFBF3,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]""")
lines=[intro]
def cue(a,b,x,y,msg,size,color,align=5,bold=0):
 lines.append(f'Dialogue: 0,{ts(a)},{ts(b)},Info,,0,0,0,,{{\\an{align}\\pos({x},{y})\\fs{size}\\b{bold}\\1c&H{color}&}}{msg}\n')
def rect(a,b,x,y,width,height,color):
 lines.append(f'Dialogue: 0,{ts(a)},{ts(b)},Info,,0,0,0,,{{\\an7\\pos({x},{y})\\p1\\1c&H{color}&}}m 0 0 l {width} 0 {width} {height} 0 {height}{{\\p0}}\n')
tags=['S2   04–05','S2   06–09','S2   21','S2   22','S3   05–07','S3   08–09']
for i,it in enumerate(q['items']):
 a=it['t'];b=it['end'];desc=it['title'].split(' · ')[1];id='R0'+str(i+1)
 for start,end,title,g in ([(a,b,desc,id)] if i!=2 else [(a,396/24,desc,id),(396/24,b,'逍遥的反应','沿用原镜')]):
  cue(start,end,31,751,g+'    '+(tags[i] if g==id else 'S2   22'),22,'ABDAB0',4,1)
  cue(start,end,30,791,title,30,'F8FAFB',4,1)
  for j in range(6):rect(start,end,1080+j*29,789,24,4,'A3D7AF' if i==j else '525552')
cue(0,q['duration'],1248,755,'排演 056   /   仅供审看',21,'D8D5CD',6)
rect(0,q['duration'],259,746,2,53,'47463F')
rect(0,q['duration'],1041,746,2,53,'47463F')
for c in q['cues']:
 a,b=c['t'],c['end'];who=c['who'].split('（')[0]
 if who=='婶婶' and a>15:who='婶婶  ·  画外'
 cue(a,b,650,750,who,21,'C0B8AE',5,1)
 cue(a,b,650,790,c['text'],33,'FFFFFF')
ass=V/'review.ass';ass.write_bytes((''.join(lines)).encode('utf8'))
assert sha(q['audio'])==q['sha256']
assert len(list((V/'frames').glob('*.png')))==874
movie=V/'motion.mp4'
sp.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number','1','-i',str(V/'frames/%04d.png'),'-i',q['audio'],'-vf',f'pad=1280:826:0:0:color=0x181e21,ass={ass.as_posix()},scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','10','-g','48','-c:a','copy','-movflags','+faststart',str(movie)],check=True)
h=sha(movie)
folder=M/'_internal'/h[:12];folder.mkdir(exist_ok=True,parents=True)
dest=folder/'motion.mp4'
if not dest.exists():shutil.copyfile(movie,dest)
assert h==sha(dest)
out=deepcopy(q)
for key in ('audio','cues','source'):out.pop(key,None)
out.update(title='第 1 集 · 客栈重拍 · Blender 动态预演 056',tagline='仅供审看 · 六条镜头 · 沿用 055 原声节选',version=M.name,editVersion=h[:12],sha256=h,video=dest.as_posix())
out['seedance']['cutSha256']=h
out['navigation']=[dict(label='对照 055 整集',href=f'/episode-preview?path={P.as_posix()}/ep01_inn055_cut&v={d["editVersion"]}'),dict(label='查看本轮六张位置图',href=f'/episode-preview?path={F.as_posix()}&audio=1&v={q["sha256"][:12]}')]
out['notes']=[dict(title='这段预演看什么',items=['走廊里，婶婶让客、回身吩咐逍遥，再走到转角。留意她是否自然离场。','门口看醉客的靴子、脚下石地和柱座。逍遥的反应镜头沿用原剪，在这里用白模还原。','蓝色是逍遥，粉色是婶婶，深灰是首领，绿色是酒剑仙。白模动作只帮助判断走位和剪点。','这是六条节选，中间省略了包店后的对话和讨酒之前的交谈。生成资料仍为原来的静态机位图，预演不上传。'])]
for i,(it,k) in enumerate(zip(out['items'],[27,202,380,483,565,828])):
 pic=folder/f'R0{i+1}.jpg'
 cv2.imwrite(str(pic),cv2.imread(str(V/f'frames/{k+1:04d}.png')),[cv2.IMWRITE_JPEG_QUALITY,95])
 it.update(image=pic.as_posix(),photoAt=k/24,referenceUse='review-only',shot=it['shot'],title=f'EP1 · R0{i+1} · '+it['title'],badge='排演 %.2f 秒'%(it['end']-it['t']))
from tools.preview_handoff import check
print(check(out,spatial=True))
(M/'preview.json').write_bytes((json.dumps(out,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
print(f'http://127.0.0.1:8766/episode-preview?path={M.as_posix()}&v={h[:12]}')
sheet(dest,[22,212,385,415,465,542,647,825],'playmotion',455,2)

