from pathlib import Path
import sys, json, hashlib, subprocess as sp, time, cv2, numpy as np
from tools import video_review, shot_take
from tools.preview_handoff import digest
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
I=E/'_internal/island_v4'
F=P/'ep01_hall080'
O=P/'ep01_hall076_cut'
T=P/'ep01_hall082_cut'
L=P/'ep01_hall082_pair'
W=I/'hall082'
V=W/'HallMatch01'
B=video_review.QUEUE/'ef4e7626aab444aea38b129d931ea163'
V.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_bytes())
def save(p,q):
 tmp=p.with_suffix('.tmp')
 tmp.write_bytes((json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode())
 tmp.replace(p)
def sha(p):return digest(Path(p))
def ff(*a):
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','6',*map(str,a)],check=True)
plan=read(B/'review.json')['plan']
assert read(B/'clicked.json')['digest']==video_review.fingerprint(read(B/'review.json'))
assert plan['source_hash']==sha(F/'preview.json')=='3f0b020f65a83a36cd5e611d6290da322da2726263cd52d5d718866bc1e24ba9'
assert len(plan['rows'])==1 and plan['rows'][0]['group']==V.name and plan['rows'][0]['seconds']==9
d=read(O/'preview.json')
src=Path(d['video'])
assert sha(src)==d['sha256']
import copy,shutil,av
from tools.preview_handoff import check
from tools.visual_usage import VisualUsage
Y=W/'edit'
q=read(Y/'verified.json')
clip=Y/'trial.mp4'
assert sha(clip)==q['output'] and sha(src)==q['src']
def nav(label,path,digest,extra=''):
 return dict(label=label,href='/episode-preview?path='+path.as_posix()+'&v='+digest[:12]+extra)
def snap(p,t,dest):ff('-ss',f'{t:.9f}','-i',p,'-frames:v',1,'-q:v',2,dest)
folder=T/'_internal'/q['output'][:12];folder.mkdir(exist_ok=True,parents=True)
export=folder/'trial.mp4'
if not export.exists():shutil.copyfile(clip,export)
assert sha(export)==q['output']
version=copy.deepcopy(d)
version.update(title='第 1 集 · 三更之约 · 东廊迎客',tagline='082 · S2 迎客重拍 · 076 原声 · 试剪未锁片',version=T.name,editVersion=q['output'][:12],video=export.as_posix(),sha256=q['output'])
seed=read(F/'preview.json')
pair=copy.deepcopy(seed)
target=L/'_internal'/q['output'][:12];target.mkdir(exist_ok=True,parents=True)
movie=target/'excerpt.mp4'
ff('-i',Y/'middle.mp4','-ss',f'{3272/24:.9f}','-i',export,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af','atrim=end_sample=432000,asetpts=PTS-STARTPTS','-c:a','aac','-b:a','256k','-movflags','+faststart',movie)
with av.open(str(movie)) as a:assert a.streams.video[0].frames==216
pair.update(title='东廊迎客 · 转身交接',tagline='082 · 试剪中的九秒 · 可切换查阅拍摄资料',video=movie.as_posix(),sha256=sha(movie),version=L.name)
pair['seedance']['cutSha256']=pair['sha256']
def join(path,doc,st):
 return nav('东廊迎客' if path==T else '对照 076',path,doc['sha256'],'&scene=s2&shot=st'+str(st))
info=dict(label='S2 复盘',href='/video-review/scenes/xianjian_retake/ep01/s2')
board=nav('对照拍摄前预演',F,seed['sha256'])
pair['navigation']=[join(T,version,3),join(O,d,3),board,info]
version['navigation']=[join(T,version,3),nav('看转身接点',T,q['output'],'&scene=s2&shot=st7'),join(O,d,7),nav('新镜与拍摄资料',L,pair['sha256'],'&view=seedance'),info]
notes=read(W/'notes.json')
for i,row in enumerate(pair['items']):
 key=row['key']
 a=next(x for x in version['items'] if x['shot']==key)
 assert abs(a['t']-3272/24-row['t'])<.001
 a['photoAt']=(3272+[12,49,76,161,211][i])/24
 assert a['t']<=a['photoAt']<a['end']
 img=folder/(key+'.jpg');snap(export,a['photoAt'],img)
 a.update(image=img.as_posix(),detail=notes[i],badge='082 试剪' if i<4 else '转身接回原镜',note='保留整集原声。' if i<4 else '02:25.33 接回保留镜头。')
 row.update(image=img.as_posix(),detail=a['detail'],badge=a['badge'],note=a['note'],photoAt=a['photoAt']-3272/24)
usage=VisualUsage(Path.cwd(),L/'preview.json',pair)
for k,ref in usage.files.items():
 if ref['referenceUse'] is None:
  source=seed['seedance']['visualUsage'][k];assert ref['sha256']==source['sha256'];ref.update(source)
pair['seedance']['visualUsage']=usage.files
assert all(Path(i['image']).exists() for i in version['items'])
assert [(i['shot'],i['t'],i['end']) for i in version['items']]==[(i['shot'],i['t'],i['end']) for i in d['items']]
print(check(pair,spatial=True))
save(L/'preview.json',pair)
print('registered as preview only',usage.register_previews())
VisualUsage(Path.cwd(),L/'preview.json',pair).check()
# Same mix as the full picture. Do not regenerate sound for this take.
adoc=copy.deepcopy(version)
audfile=folder/'screen.m4a'
ff('-i',export,'-map','0:a:0','-c:a','copy','-movflags','+faststart',audfile)
def hash_audio(p):
 h=hashlib.sha256()
 with av.open(str(p)) as m:
  for pkt in m.demux(audio=0):
   if pkt.pts is not None:h.update(bytes(pkt))
 return h.hexdigest()
assert hash_audio(audfile)==q['unchanged'][2]
adoc.pop('video')
adoc.update(audio=audfile.as_posix(),sha256=sha(audfile),title='第 1 集 · 三更之约 · 整集有声分镜',tagline='082 · 正片原声及逐镜画面 · 试剪未锁片')
adoc['navigation']=[nav('播放整集',T,q['output']),join(T,version,7),board,info]
anav=nav('有声分镜',T,adoc['sha256'],'&audio=1')
version['navigation'].insert(-1,anav)
save(T/'audio_preview.json',adoc)
print('audio',adoc['sha256'],flush=True)
save(T/'preview.json',version)
print(q['output'],pair['sha256'],len(version['items']))
