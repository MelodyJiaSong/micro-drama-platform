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

from tools.scene_review import Scene,Episode
M=Path('.audit/adhoc_agents/2026-12-27/hall082')
Y=W/'edit'
q=read(Y/'verified.json')
s=Scene('xianjian_retake','ep01','s2')
assert all(s.latest[k]['state']=='edited' for k in ('hall-set-match','hall-extra'))
u=V/'renders/20261227-152849_68ac3bab'
g=read(u/'generation.json')
assert sha(u/g['video'])==q['original']==sha(V/'original.mp4')
assert sha(Y/'review.mp4')==q['clip']
assert sha(V/'continuity.mp4')==q['take'] and sha(V/'continuity.json')==q['timing']
assert sha(W/'continuity.py')==q['edits'] and sha(W/'splice.py')==q['export']
assert sha(I/'hall075/edit/text.ass')==q['subtitle']
assert sha(src)==q['src']
assert sha(V/'aligned.mp4')==read(V/'continuity.json')['sourceTake']
def ref(f):return dict(path=f.as_posix(),sha256=sha(f))
proof={}
for name,source,report in [('take',V/'aligned.mp4','117f53eec9bbcf5c59a828f0ac6a38212cb61202e0f461fa30a205a6862d339d'),('cut',Y/'review.mp4','2d4e0371cbc093ee4ae193ad70e7ce7c9630b8014d8d0b4c8722f2d36952658c')]:
 path=M/'spawns'/name/'output.md'
 assert sha(path)==report and 'blockers: []' in path.read_text(encoding='utf8')
 proof[name]=dict(source=ref(source),report=ref(path),role='取材，原条另看' if name=='take' else '独立观众，只看 02:13–02:29 带声片段')
links=[]
for folder in [T,L]:
 doc=read(folder/'preview.json')
 assert sha(doc['video'])==doc['sha256']
 ct=folder/'_internal/cuts'/doc['sha256'][:12]/'index.json'
 ch=read(ct)
 assert ch['sha256']==doc['sha256'] and ch['timeline']==sha(folder/'preview.json')
 links.append(dict(preview=ref(folder/'preview.json'),video=ref(Path(doc['video'])),cuts=ref(ct),boundaries=sum(i['boundary'] for i in ch['cuts']),extra=sum(not i['boundary'] for i in ch['cuts']),items=len(doc['items'])))
assert links[0]['items']==115 and links[0]['video']['sha256']==q['output'] and links[1]['items']==5
assert [(i['shot'],i['t'],i['end']) for i in d['items']]==[(i['shot'],i['t'],i['end']) for i in read(T/'preview.json')['items']]
assert sha(Path(read(T/'audio_preview.json')['audio']))==read(T/'audio_preview.json')['sha256']
assert q['unchanged'][0]==8295 and q['patch']==[3272,3488]
assert g['submit_id']==read(B/'0.json')['receipt']['submit_id']
assert g['prompt_sha256']==sha(u/'prompt.txt') and len(g['refs'])==10
assert sha(W/'rotoscope.py')==read(V/'continuity.json')['matte']
assert not any(i['frame']==3488 for i in read(Path(links[0]['cuts']['path']))['cuts'])
play=read(Y/'playback.json')
assert play['source']==q['output'] and play['end']>=345.60 and not play['error'] and not play['errors']
conform=dict(group=V.name,version=T.name,state='edited',lock=False,approval='080 清单仅本组，剪辑待用户看',original=ref(u/'generation.json'),review=ref(u/'review.md'),proof=proof,edit=ref(Y/'verified.json'),timeline=ref(V/'continuity.json'),comparison=ref(W/'edited.json'),playback=ref(Y/'playback.json'),results=links,boards=ref(T/'audio_preview.json'),resolution=[1280,720],fps=24,duration=345.625,changedFrames='[3272,3488)',unchangedVideoPackets=8079,mix='保留 076 全部 AAC 包，核对 SHA-256。主会话从头到尾分段原速回听。没有新配音或新配乐，没有做远程语音转写。',web='实播起止和六场跳转，ST7 落点 143.97 秒。逐一读取 115 张预览帧、十份实传媒体并比对摘要。核对原声页和双模式的暂停与播放，复盘两页可读。首轮整集自动播放检测超时，连续播放复测详见 playback.json。',visual='按本次两份切点清单逐页抽看。整集 37 页，补段 1 页，额外候选以追逐、过门和摇镜为主。修复段内部没有额外快变。另查未被自动筛选标出的 3487→3488 转身，左侧木栏、楼梯、白瓶及右格门连贯。',remaining=['02:16.33 省略走近，接入稍快。','原镜 ST8 在称呼时已有整句字幕。','S3 ST5 和 ST8 的三项待重出问题不在 080 本批。','新组单独审查，旧 ST3–ST7 单镜资料包没有重编。没有正式场剪决定，未走整集锁片确认。'])
save(Y/'conform.json',conform)
print(sha(Y/'conform.json'),[(z['boundaries'],z['extra']) for z in links],len(play['seen']),play['absent'])