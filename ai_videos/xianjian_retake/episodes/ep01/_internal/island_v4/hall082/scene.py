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
import copy
S=Scene('xianjian_retake','ep01','s2')
assert S.codes['hall-set-match']=='XJ-EP01-S2-07' and S.latest['hall-set-match']['state']=='pending'
assert 'hall-extra' not in S.latest
Y=W/'edit'
verified=read(Y/'verified.json')
assert verified['output']==read(T/'preview.json')['sha256']
assert verified['original']==sha(V/'original.mp4') and verified['clip']==sha(Y/'review.mp4')
actual=read(F/'preview.json')['seedance']['groups'][0]
row=plan['rows'][0]
assert Path(actual['promptPath']).read_text(encoding='utf8').strip()==row['prompt'].strip()
assert [(i['path'],i['sha256']) for i in actual['inputs']]==[(i['path'],i['sha256']) for i in row['inputs']]
native=dict(label='HallMatch01 · 本次回片',model='Seedance 2.5',role='080 实传材料和带声原条。仅供核对，未直接放入正片。',video=(V/'original.mp4').as_posix(),prompt=actual['promptPath'],refs=row['inputs'],spec='9 秒 · 720p · 16:9 · 360 积分')
clip=dict(label='082 · 迎客前后连看',role='02:13–02:29，含前后原镜及原声。第 12.33 秒接回 ST7 后半。',model='整集试剪',spec='16 秒 · 720p · 24 帧/秒',video=(Y/'review.mp4').as_posix(),refs=[])
section=dict(label='082 · 九秒修复段',role='保留整集原声。用同条空廊画面修正随从人数，对齐保留镜。',model='剪辑合成',spec='9 秒 · 1280 × 720',video=read(L/'preview.json')['video'],refs=[])
prev=dict(label='076 · 原声和保留镜',role='本版沿用此混音，保留第 3488 帧起的原镜。末段静止区域以该接点配准。',model='原试剪',spec='5 分 45.625 秒 · 24 帧/秒',video=src.as_posix(),refs=[])
def continued(key,solution,evidence,materials):
 a=copy.deepcopy(S.latest[key])
 a.update(state='edited',solution=solution,groups=[],materials=materials)
 a['analysis']['evidence']=evidence
 return a
pose='连续中广景，首领的双手一直放下。蓝巾先入右侧客房，灰衣随后。首领转头看向房门，婶婶叫逍遥时又转回来。'
a=continued('hall-set-match','按原东廊完成一次九秒补拍。婶婶转身前后，左边的栏杆和楼梯、廊尾白瓶及右边的红色格门保持在同一侧。02:25.33 接回原镜，待用户看片。','076 和 082 的第 3487→3488 帧，另对照 080 原条全程。'+pose,[clip,section,native,prev])
metric=read(W/'edited.json')
mark=metric['offsets']['215']
a['analysis'].update(decision='第 3272–3487 帧改用补拍修复版。保留整集原声、镜长和接回点，不新增公共用例。',rationale='TC-0065 的立柱与窗框在正立面图中测距，TC-0023 只查固定区域偏色。本次为透视长廊，楼梯、廊尾花瓶及门列要与保留段逐项比较。未对本片运行这两套样本。')
a['analysis']['evidence']+=f" 切点的画面特征匹配内点由 {metric['baseline']['inliers']} 增至 {mark['inliers']}，位移中位数 {mark['median_shift_px']} 像素。此数只辅助核对，包含对齐时使用的静态区域。"
b=dict(id='hall-extra',state='edited',origin='review',groups=[],shots=['s2_st3','s2_st4','s2_st5'],problem='HallMatch01 拍摄原条中，蓝巾和灰衣身后又露出一名灰衣人，随后第三个人也往房内走。',solution='使用原条第 128 帧的空廊局部补回后方，按人物活动逐帧保留前景。婶婶伸手指引，两名随从依次进门，廊上留下三人。按原声重排表演节奏。待用户看片。',materials=[section,native,clip],analysis=dict(cause='同色衣帽的第三名随从出现在新拍原条。前半张脸和脚被遮挡，两人走开后才露出全身。',precheck='080 实传的提示词、五人走位视频、两名随从的造型及下一镜接点只要求两人入房。可以检查参考是否自相矛盾，无法单凭材料排除生成后多出的角色。',miss='生成前的人员与位置审查不包含尚未生成的逐帧结果。本次在回片审看发现，原条未直接采用。',prevention='预演中错开两名随从的头和肩，核对数目。回片跟踪背后露出的脸、脚和离开方向，同时核对反向遮挡与客房关门前的人数。',decision='本剧留存原条和修复段对照，不扩展公共用例。',rationale='TC-0020 针对无人空景，TC-0012 检查文字拍摄计划缺项与顺序，均不判断视频中人物被遮挡后又出现。未运行样本。过客、镜面及有意揭示人物不能按单帧人数一概判错。',evidence='原条第 25、68、91、102、120 帧与修复版的对应时点，重点看蓝巾的肩、婶婶的手及灰衣袍摆。脚步和门口均保留在画面中。'))
c=continued('hall-reaction','婶婶转身招呼时，蓝巾放下袖子，灰衣随从等他让出空隙才跟进房。两个人的过门过程都在原中广景里。','082 第 3272–3407 帧。以九秒试剪从第 0 帧计，36–39 帧婶婶抬手，40 帧起蓝巾迈步，58–61 帧靴尖逐渐被门柱遮挡。带声独立审看可辨两人先后入门。',[clip,section])
d1=continued('hall-cut-pose','同一次拍摄覆盖迎客、让路与交代。保留首领双手垂下转身的过程，未插入其他姿态。','082 第 3272–3487 帧。'+pose,[clip,section])
e1=continued('hall-listener','首领目送客人，随婶婶招呼逍遥转回头。回身后看向逍遥，保留原声和转身接点。','082 第 3408–3487 帧。可以读到转头，具体眼神落点和点头幅度较轻。独立审看片段中，02:25.33 能接上婶婶的肩背和两名男子的位置，正常速度未见回跳。',[clip,section])
g=continued('gaze','保留五人全景和同一扇门。两名随从一前一后进房，未裁去入门过程。','082 第 3272–3407 帧。独立观众能分清两名随从和留在外面的黑衣客。02:16.33 从栏边切到群像仍稍快，未加走路过渡。上一版的背景问题及原条的人数另列。',[clip,section])
S.append(dict(title='082 · 东廊迎客补拍接回整集',name=S.name,before=O.name,after=T.name,storyboard=T.name,issues=[a,b,c,d1,e1,g]))
latest=Scene(*S.key)
print(len(latest.rounds),latest.codes,latest.pending)
print([(u['id'],u['groups']) for u in Episode('xianjian_retake','ep01').pending])
