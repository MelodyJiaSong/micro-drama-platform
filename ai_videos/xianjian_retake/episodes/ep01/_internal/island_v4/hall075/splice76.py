from pathlib import Path
import json,cv2,numpy as np,hashlib,copy,subprocess as sp
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
I=E/'_internal/island_v4'
U=I/'inn056'
D=Path('.audit/adhoc_agents/2026-12-26/ep1s2-motion')
D.mkdir(exist_ok=True,parents=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
d=read(P/'ep01_inn071_cut/preview.json')
src=Path(d['video'])
from tools.scene_review import Scene,Episode
s=Scene('xianjian_retake','ep01','s2')
def sheet(p,ks,name,w=310,n=4):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(D/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))
p=next((E/'scenes/s2/groups/g2/renders').glob('*614cc374/generation.json'))
j=read(p)
sha=lambda f:hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
from tools.preview_handoff import check
from PIL import Image
import shutil
H=I/'hall074'
F=P/'ep01_hall074'
R=F/'_internal'
for dpath in [H,R,H/'frames']:dpath.mkdir(exist_ok=True,parents=True)
save=lambda f,x:f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups'][0]
def frame(v,k):
 c=cv2.VideoCapture(str(v));c.set(1,k);ok,x=c.read();c.release();assert ok;return x
def small(im,w=620):
 return cv2.resize(im,(w,round(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA)
W=I/'hall075';W.mkdir(exist_ok=True)
B=Path('.audit/video_review')/read(H/'review.json')['batch']
plan=read(B/'review.json')['plan']
assert sha(F/'preview.json')==plan['source_hash'] and len(plan['rows'])==1 and plan['rows'][0]['group']=='HallAct01' and plan['rows'][0]['seconds']==9
assert sha(src)==d['sha256']
import av,sys
from fractions import Fraction
real=True
take=W/'HallAct01'/'aligned.mp4' if real else R/'preview.mp4'
if real:
 assert (W/'HallAct01/video.json').exists()
 assert sha(take)==read(W/'HallAct01/alignment.json')['sha256']
name='ep01_hall076_cut' if real else 'ep01_hall076_offline'
out=P/name
temp=W/('edit' if real else 'offline')
temp.mkdir(exist_ok=True)
t0,t1,t2=3272,3488,3504
with av.open(str(take)) as c:
 st=c.streams.video[0];assert (st.frames,st.width,st.height,st.average_rate)==(216,1280,720,24)
orig=(U/'dialogue3272.ass').read_text(encoding='utf8')
txt=orig.split('Dialogue:')[0]+"""Dialogue: 0,0:00:00.04,0:00:01.21,Main,,0,0,0,,怎么才来啊？
Dialogue: 0,0:00:01.35,0:00:03.30,Main,,0,0,0,,嘿，几位客官，里边请！
Dialogue: 0,0:00:05.75,0:00:07.31,Main,,0,0,0,,逍遥，替我招呼着。
Dialogue: 0,0:00:07.57,0:00:08.65,Main,,0,0,0,,我去备酒菜。
"""
if not real:txt+='Dialogue: 1,0:00:00.00,0:00:09.00,Main,,0,0,0,,{\\an7\\fs26\\pos(32,26)\\bord1.4}走位预演  /  待回片\n'
sub=temp/'text.ass'
sub.write_text(txt,encoding='utf8')
def ff(*args):sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*map(str,args)],check=True)
ff('-i',take,'-ss',f'{t1/24:.9f}','-i',src,'-filter_complex',f'[0:v]setpts=PTS-STARTPTS,setsar=1,ass={sub.as_posix()}[a];[1:v]trim=end_frame=16,setpts=PTS-STARTPTS,setsar=1[b];[a][b]concat=n=2:v=1:a=0,setparams=range=tv:color_primaries=unknown:color_trc=unknown:colorspace=bt709[vid]','-map','[vid]','-frames:v',232,'-an','-c:v','libx264','-threads',8,'-preset','veryfast','-crf',11,'-g',48,'-x264-params','colorprim=undef:transfer=undef:colormatrix=bt709','-colorspace','bt709','-color_primaries','unknown','-color_trc','unknown','-pix_fmt','yuv420p',temp/'middle.mp4')
with av.open(str(src)) as m,av.open(str(temp/'pic.mp4'),'w') as dst:
 st=m.streams.video[0];outstream=dst.add_stream_from_template(st)
 total=0
 def emit(p,n):
  global total
  assert p.time_base==Fraction(1,12288)
  p.pts+=512*n;p.dts+=512*n
  assert p.dts==(total-2)*512
  p.stream=outstream;dst.mux(p);total+=1
 for p in m.demux(st):
  if p.dts is None:continue
  k=p.pts//512
  if k==t0:
   assert p.is_keyframe
   with av.open(str(temp/'middle.mp4')) as q:
    qs=q.streams.video[0]
    assert qs.frames==232 and qs.codec_context.extradata==st.codec_context.extradata
    for x in q.demux(qs):
     if x.dts is not None:emit(x,k)
  if k==t2:assert p.is_keyframe
  if not t0<=k<t2:emit(p,0)
 assert total==8295
video=temp/'trial.mp4'
ff('-i',temp/'pic.mp4','-i',src,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',video)
def digest_packets(f):
 with av.open(str(f)) as v:
  m=hashlib.sha256();a=hashlib.sha256();nov=0
  for p in v.demux():
   if p.pts is None:continue
   if p.stream.type=='audio':a.update(bytes(p))
   else:
    nov+=1
    if not t0<=p.pts//512<t2:m.update(bytes(p))
  return (nov,m.hexdigest(),a.hexdigest())
ok=digest_packets(video);assert ok==digest_packets(src)
assert ok[0]==8295
print('unchanged audio, video outside patch',ok,flush=True)
folder=out/'_internal'/sha(video)[:12];folder.mkdir(exist_ok=True,parents=True)
shutil.copyfile(video,folder/'trial.mp4')
q=copy.deepcopy(d)
q.update(title='第 1 集 · 三更之约 · '+('东廊试剪' if real else '东廊走位套剪'),tagline='076 · '+('S2 新镜试剪 · 071 原声' if real else '02:16.33–02:25.33 为带标记的 Blender 走位预演，尚未换成真人镜头'),version=name,editVersion=sha(video)[:12],video=(folder/'trial.mp4').as_posix(),sha256=sha(video))
def link(label,p,stamp,extra=''):
 return dict(label=label,href='/episode-preview?path='+p.as_posix()+'&v='+stamp[:12]+extra)
q['navigation']=[link('看东廊交接',out,q['sha256'],'&scene=s2&shot=st3'),link('对照 071 原片',P/'ep01_inn071_cut',d['sha256'],'&scene=s2&shot=st3'),link('本轮拍摄资料',F,read(F/'preview.json')['sha256'],'&view=seedance')]
for i,jj in enumerate(read(F/'preview.json')['items']):
 row=next(x for x in q['items'] if x['shot']==jj['shot'])
 k=t0+round(jj['photoAt']*24)
 img=folder/(row['shot']+'.jpg')
 ff('-ss',f'{k/24:.8f}','-i',video,'-frames:v','1','-q:v','2',img)
 row.update(image=img.as_posix(),photoAt=k/24,detail=jj['detail'],note=jj['note'],badge='076 试剪' if real else '预演占位',subtitle=jj['subtitle'])
for k in ['notes','links','part']:q.pop(k,None)
q['navigation'].append(dict(label='本场复盘',href=s.url))
q['items'][next(i for i,x in enumerate(q['items']) if x['shot']=='s2_st7')]['badge']='转身接回 071'
save(out/'preview.json',q)
save(temp/'verify.json',dict(src=d['sha256'],take=sha(take),output=q['sha256'],patch=[t0,t1],copyAfter=t2,unchanged=ok,previewOnly=not real))
print(out,q['sha256'][:12])

