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

import copy
from tools import video_review
A=F/'audio_preview.json'
q=read(A)
G={g['id']:g for g in q['seedance']['groups']}
B=Episode('xianjian_retake','ep01')
assert not B.pending
assert read(W/'ready.json')==read(E.parents[1]/'production_checklist.json')
def build(s):
 scene=s.key[-1]
 if scene not in ('s2','s3'):return
 def retake(uid,numbers,problem,solution,cause,precheck,miss,prevention,rationale,evidence):
  gs=[G[f'R{n:02}'] for n in numbers]
  issue=copy.deepcopy(s.latest[uid])
  issue.update(shots=[g['shots'][0]['staging']['key'] for g in gs],origin='user',state='pending',problem=problem,solution=solution,groups=[g['id'] for g in gs],analysis=dict(cause=cause,precheck=precheck,miss=miss,prevention=prevention,decision='不新增专项用例。',rationale=rationale,evidence=evidence))
  m=[dict(label=g['id']+' · '+g['title'],role=f"待拍 · {g['seconds']} 秒 · 位置图和拟提交原件",prompt=g['promptPath'],refs=g['inputs']) for g in gs]
  issue['materials']=m+issue['materials']
  return issue
 if scene=='s2':
  assert len(s.rounds)==2
  issues=[retake('gaze',[1],
   '02:17.71–02:22，删掉突兀的盯人特写后，迎客后半改用局部放大。看不清客人怎么进房，也丢了五个人的关系。',
   'R01 连拍 st4–5。保留左右两侧的人和房门。婶婶让路，两位随从从首领身后依次进房，她再转回逍遥。原先借来的盯人特写不恢复。',
   '替掉盯人镜头时，放大了原片左侧来取婶婶回身。','可先检查是否有一条能完整拍下让客、入房和回身的群像镜头。','只核对人物有没有重复出现，没有要求镜头中看得到客房入口和随从的完整路线。',
   '拍前在位置图上核对门口是否被遮挡。回片后从随从跨门到掌柜回身连看，若动作被截掉，不能用放大脸部冒充完成。','TC-0012 核对顺序，不判走位能否入画。保留多少环境取决于这个镜头讲的事。',
   '054 的 3390–3477 帧只用 832×468 区域，影响 st5 后半至 st7 开头。后半交给 R02。'),
  retake('hall-transition',[2],
   '02:22–02:33.13，st7 接 st8 时掌柜突然消失。055 插了逍遥的近景，走廊纵深和两人同时反应都丢了。',
   'R02 从 st6 连拍到 st9。随从已经进房，掌柜交代备菜再走远。首领在她还看得见时叫“小二”，继续说完包店条件。整条不切近景。',
   '旧两组重复拍随从进房，接起来时掌柜还没走完。055 用逍遥的脸遮住这个跳变。','生成前就能查出两组重复入房、掌柜没有完整离场路线。','按单组核对人物名单，没有检查上镜留在画面里的人在下镜如何离开。',
   '让掌柜走远、伙计转身、首领开口在同一条内发生。前一条只到她转身，不再重复入房。','TC-0044 管动作先后，无法代替查退场路线。先在分镜交接中明确该动作。','055 的 3520–3548 帧从 672×378 放大。R02 从 055 的 3408 帧对应情节起拍，横跨原切点。'),
  retake('seated-feet',[3,4],
   '03:09.25 和 03:12.58，两个近景虽然藏住了反向的靴尖，也藏住了酒剑仙为什么挡路。',
   'R03 全景看清挡路，保留逍遥原来的反应。R04 接脚步声，在全身景里回头。两条都让脚落在门槛内的石地，背靠同一根柱子。婶婶画外音沿用 055。',
   '旧位置图只有靠柱的人，提示词要求沿门槛伸脚。两次裁切后看不出脚和来路的关系。','拍前可校验落点在门槛哪侧，而不限制脚部表演。','先前只绑定肩背和柱子。画面不露靴子就没有可核实的挡路动作。',
   '将同一落脚区域投影到 R03–06。要求全身、石地、柱座和门槛可分辨，不能靠裁脚验收。','TC-0052 关注固定支撑物。脚是否应挡路取决于剧情，不能把所有姿势变化都判错。','055 在 4542–4567、4622–4672 帧裁到 864×486、720×405。四机位都令椭圆中心位于堂内，门槛在后。')]
 else:
  assert len(s.rounds)==1
  issues=[retake('foot',[5],
   '03:27.33 开始，近景遮掉了醉客赖着不走的动作。逍遥的拒绝和两人站坐距离也被切散。',
   'R05 覆盖 st5–7。全景连续拍下醉客叫住逍遥、逍遥拒绝却停住脚。靴子不抬上木槛，人物不换支撑，原有两句在一条里说完。',
   '用听者的局部反应盖住原片抬脚动作，同时失去了说话人的表演。','拍前能检查脚下材质、来路和拒绝时两人是否同时可见。','原方案只写屈膝和右柱，没有明确角色受力点和必须同时看见的反应。',
   '用 R03 的落点校准 R05，把听者停步和醉客赖着不走作为同一全景的验收内容。','TC-0052 只检验倚靠物，不涉及双人戏的画面取舍。','054 的 5000–5064 帧从 720×405 放大。R05 从 4976 帧情节点延续至 5222 帧前。'),
   retake('knock',[5],
   '讨酒时两声木响和脚下石地不符。055 压低了撞击声，原动作与声音仍需一起核对。',
   '共用 R05，不多出一条。要求靴子留在石地，没有踩木板的动作和声音。优先使用合格的同期对白。',
   '原片在抬脚时带有木响。','生成前能指出地面与拟发声物体，不能提前听见模型的实际输出。','原稿没有同时交代脚下材质和声音来源。','脚下写明石板，靴子不踢门槛。回片同时检查动作与声音，保留自然衣料声。','音色和材质需要结合剧情及实际音轨判断，不把一个音效扩大为跨剧本规则。','原 S3 G2 的两声撞击与对白同轨。R05 与上一项为同一组，仅计费一次。'),
   retake('post',[6],
   '03:37.58–03:42.88，柱边的院景经过局部拼补。观众仍需从很窄的背景判断背后是门还是柱子。',
   'R06 连拍 st8–9。用原生双人中广景同时交代柱子、门扇和两人表情。酒剑仙比一小口，逍遥迟疑。保留反应，不再贴背景。',
   '原构图把柱与门板压在一起，修补只改变边缘，没有恢复空间纵深。','生成前可在同一模型中核对肩背、柱身和门扇前后关系。','过去混剪不同来源，画面能看到木色就被当成靠柱。','四机位固定 P1，柱后留空再见门扇。对照落脚点与院子，回片需看清支撑轮廓。','TC-0052 已覆盖固定支撑。它能指出参考中的冲突，不能保证模型输出或后期拼补后的轮廓。','055 的 5222–5348 帧仍用 054 修补画面，R06 直接拍摄这一段。')]
 return dict(title='原景别重拍 · 056 待审',name=s.name,before='ep01_inn055_cut',storyboard=F.name,issues=issues)
entries=[(s,build(s)) for s in B.scenes if s.key[-1] in ('s2','s3')]
B.pending=[i for s,z in entries for i in z['issues']]
for s,z in entries:s.pending=z['issues']
plan=video_review.snapshot(A.as_posix(),B.reasons())
B.validate(plan)
assert len(plan['rows'])==6 and sum(x['seconds'] for x in plan['rows'])==42
print('scope OK',flush=True)
for s,z in entries:s.append(z)
b=Episode('xianjian_retake','ep01')
batch=b.prepare(A.as_posix())
print(batch,b.current()[0],b.url)

