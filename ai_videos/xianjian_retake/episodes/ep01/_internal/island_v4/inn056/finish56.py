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
from tools import video_review as review
ad=Path('.audit/adhoc_agents/2026-12-25/inn056/spawns/cut056')
with (ad.parents[1]/'events.jsonl').open('a',encoding='utf8')as log:
 print(json.dumps(dict(ts=review.now(),task_id="inn056",type="exec.unit.completed",work_unit_id="cut056",work_unit_kind="review",reviewer="trialviewer",report=hashlib.sha256((ad/'final.md').read_bytes()).hexdigest(),note="两处声音修订复核")),file=log)
version='ep01_inn056_cut'
z=read(P/version/'preview.json')
assert z['editVersion']=='36f8abb1e6f8'
assert hashlib.file_digest(Path(z['video']).open('rb'),'sha256').hexdigest()==z['sha256']
ep=Episode('xianjian_retake','ep01')
changes={
'gaze':('改用 R01 五人中广景。随从先后入房，婶婶转向逍遥。取消独立盯人插镜。','已核对进房顺序及台词。'),
'hall-transition':('换用 R02 的连续镜头，婶婶边走远，首领边叫住小二。保留逍遥抬头和首领说完的反应，按两人各自的响度调整原声。','02:22 起连续约 11.6 秒，没有硬切到脸部。'),
'seated-feet':('两次出现都选 R04 的原生全景，中间保留逍遥反应。R03 双腿伸直，不能与屈膝的 R04 直连，留作对照。','03:09 与 03:12 取 R04 的 0–25 帧和 42–92 帧，石座、柱身与靴子保持一致。'),
'foot':('已恢复 R05 双人全景，修去靴子旁的绿点。建议下一轮重拍这段，保留 R04 的柱径、石座与门槛内侧落脚点，明确逍遥在堂内。位置图删除单独的彩色脚点。','03:27.33 的 R05 两人看起来在门槛外，和 R04 屈膝坐在堂内石地上的位置对不上。'),
'knock':('减轻 03:12–03:14 的画外脚步，移除讨酒段对白间的碰响，保留原混音的底乐。“哎呀”衔接前版原声，“你赶快走吧”保留完整尾字。','声音复核通过，仍能听到“没酒喝”起音略亮。'),
'post':('先保留 R06 全景供对照。建议待上个镜头站位确定后，以同一根柱子、石座和靴子接地点为准补拍，走位一致再切反应。','03:37.58 切至 R06，右柱变细，靴子和袍摆搭到门槛，逍遥更靠近镜头。')}
for s in ep.scenes:
 if s.key[-1]not in ('s2','s3'):continue
 if s.rounds[-1]['title'].startswith('056 整集试剪'):continue
 issues=deepcopy(s.rounds[-1]['issues'])
 for item in issues:
  uid=item['id'];item['solution'],obs=changes[uid]
  mats=[]
  for g,m in zip(item['groups'],item['materials']):
   assert m['label'].startswith(g)
   row=read(W/g/'video.json')
   m.update(role='原片对照 · 未采用' if g=='R03' else '056 试剪原片',video=(W/g/'original.mp4').as_posix(),model='Seedance 2.5',spec=f"720p · {row['credits']} 积分")
   mats.append(m)
  item['materials']=mats
  item['state']='edited'
  item.pop('groups')
  a=item['analysis']
  a['evidence']=obs
  if uid in ('foot','post'):
   item['state']='pending';item['problem']=obs;item['groups']=['P01' if uid=='foot' else 'P02']
   item['missing']='仅为建议，下轮参考与清单尚未准备，未获出片授权。'
   a.update(cause='三维场景相同，但每条视频单独推断柱径、门槛遮挡和脚的位置。小色点还可能被画成实物。',precheck='提交前可检验两张位置图里柱身宽度、门槛两侧、鞋底及石座接触关系是否可辨。回片才能确认模型是否保留这些关系。',miss='上次检查验证了机位和空间坐标，未充分检查简图能否让人单看轮廓就认出门槛内外，细小定位点有误入画面的风险。',prevention='只保留粗略人物体块。用相邻机位的无字投影对照石座和门槛遮挡，先由独立审稿人辨认谁在门内、脚落在哪里。不能明确辨认就先改参考。',decision='沿用 TC-0052，不为单剧新增案例。',rationale='现有用例针对固定支撑关系，能发现输入冲突，无法保证生成模型复原。先强化原用例对可辨性的审查。')
  print(s.codes[uid],item['state'])
 s.append(dict(title='056 整集试剪 · 原景别与声音复核',name=s.name,storyboard=F.name,before='ep01_inn055_cut',after=version,issues=issues))
ep=Episode('xianjian_retake','ep01')
print(ep.url,ep.receipts,len(ep.pending))

