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

from datetime import datetime, timezone, timedelta
import shutil
q=read(W/'edit/verified.json')
a=read(B/'0.json')
meta=read(V/'video.json')
row=plan['rows'][0]
srcp=Path(read(F/'preview.json')['seedance']['groups'][0]['promptPath'])
assert srcp.read_bytes()==row['prompt'].encode('utf8')
sid=a['receipt']['submit_id']
assert sid==meta['sid']==read(V/'status.json')['sid']=='68ac3bab-dece-49af-ab18-de91ca1e700f'
assert a['request_id']=='986b6c4a-60ad-5d2a-bc80-4b6ce1ba9b9b'
assert read(V/'status.json')['status']=='success'
assert meta['credits']==a['receipt']['credit_count']==360
assert sha(V/'original.mp4')==q['original']==meta['sha']
assert sha(Path(read(T/'preview.json')['video']))==q['output']=='c7192064a751581a0d53e942f497059b552eaaba2053b5a7aeb3674a7fbec0ab'
assert len(row['inputs'])==10
assert all(sha(i['path'])==i['sha256'] for i in row['inputs'])
dt=datetime.fromisoformat(meta['at']).astimezone(timezone(timedelta(hours=8)))
folder=V/'renders'/(dt.strftime('%Y%m%d-%H%M%S')+'_'+sid[:8])
folder.mkdir(exist_ok=True,parents=True)
take=folder/('ep1_s2_'+V.name+'_'+sid[:8]+'.mp4')
if not take.exists():shutil.copyfile(V/'original.mp4',take)
assert sha(take)==meta['sha']
p=folder/'prompt.txt'
if not p.exists():shutil.copyfile(srcp,p)
assert p.read_bytes()==srcp.read_bytes()
record=dict(key='ep1_s2_'+V.name,group=V.name,take=folder.name,submit_id=sid,request_id=a['request_id'],submitted_at=a['at'],model=plan['model'],stage='final',duration_s=row['seconds'],ratio=plan['ratio'],resolution=plan['resolution'],credits=meta['credits'],downloaded_at=dt.isoformat(timespec='seconds'),video=take.name,video_sha256=meta['sha'],request_log=(E/'_internal/request_log.md').as_posix(),prompt_sha256=sha(p),refs=[dict(i,src=i['path'],key=i['name']) for i in row['inputs']],from_take=None,no_draft='080 清单单条 720p 补拍，独立核准后直接生成。仅进试剪，未锁片。',source=plan['source'],source_sha256=plan['source_hash'],batch=B.name,shots=[i['key'] for i in row['shots']])
if not (folder/'generation.json').exists():save(folder/'generation.json',record)
assert read(folder/'generation.json')==record
review=folder/'review.md'
body="# 审核 · 东廊迎客 HallMatch01\n\n**082 供用户试看，原条未直接采用。** 本次只拍一次，修改范围为 S2 ST3 至 ST7 的前半，整集 02:16.33 至 02:25.33。ST7 后半沿用 076。用户尚未批准剪辑或锁片。\n\n## Vision\n\n第一场想先让人笑这小子拔不出剑，等他拿起白巾时，又舍不得他离开这间客栈。婶婶怕他重走父母的路，逍遥把喜欢这个家藏在玩笑里。这里要让观众看出她只对自家孩子低声埋怨，看见客人立刻换上笑脸，也要看得出黑衣客在等她走。\n\n## 对的\n\n- 逍遥的白巾在画面左边，发束、腰带和前一镜可认。婶婶先看逍遥，他低头赔笑。婶婶向客人扬声，收手再回头，终于把客人交到他手里。\n- 左边栏杆外能看到天井，楼梯和尽头白瓶从头就在。右边门柱、红格窗和地上斜光没有在她转身时换掉。黑衣客双手放下，先看同伴再回过头来。\n- 取材原声有埋怨、迎客和交代。整集仍用 076 的声音和字幕时间。迎客、过门脚步、关门和称呼先后可辨，转身后黑衣客才开口。\n\n## 不对的\n\n- 原条从蓝巾和灰衣身后又露出一人。第 84–97 帧能看清两名灰衣随从分开走，导致三个随从进入客房。门口另有一块不随木纹变化的褐色三角，蓝巾前靴在门柱旁瞬间变尖。原条不能整段进片。\n- 首次修复稿移除了多余人物，但蓝巾起步早于手势，前靴在第 49–50 帧的消失仍突兀。该版只作取材依据。\n- 终剪候选保留 02:16.33 从较暗的栏边单人镜直接切亮走廊，走到婶婶身旁的几步仍省略。逍遥含笑低头稍久，点头轻。门由内合上，谁拉门不可见。原片下一句在“小二”出现时整句字幕已可读，这次没有改动后续字幕。\n\n## 结论\n\n用同条第 128 帧里空出来的走廊修补后景，随人物遮挡逐帧保留手、靴和衣摆。门槛补回木地板纹理。分别调整前后景动作时序，末段参照第 3488 帧的固定建筑接回原镜。未裁去进门和转身。保留的两位随从都进了同一间客房。带原声的独立观众审查未发现阻断，正常速度看转身连续。审查范围为本次取材和有声前后 16 秒，未作整集锁片验收。\n\n## 怎么看\n\n1. [从 S2 ST3 开始看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall082_cut&v=c7192064a751&scene=s2&shot=st3)。九秒段从第 0 帧算，36–39 帧手臂抬起，40 帧开始迈步，58–61 帧靴尖被门柱逐渐遮住。灰衣随后越槛，第 93 帧附近廊上只剩三人。\n2. [直接看转身](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall082_cut&v=c7192064a751&scene=s2&shot=st7)。比较整集第 3487 和 3488 帧。左栏、台阶、廊尾白瓶与红门透视一致。逐帧看肩背略缓，正常速度未见明显停顿。保留镜对齐已使用部分建筑区域，特征点结果只作辅助。\n3. [复盘看原条和修改前后](http://127.0.0.1:8766/video-review/scenes/xianjian_retake/ep01/s2) · [九秒与本批十份参考](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall082_pair&v=900c12019ca6&view=seedance)。本机可看。\n\n## 表演与看点\n\n婶婶低声怪他来迟，转身先把路指给客人，再笑着回头把人交给他。蓝衣先走，灰衣等出空隙才跟。两人进屋以后，廊上短暂安静，黑衣人看着逍遥。等婶婶走开，客人才说出要包下客栈。画面和声音能交代这层变化。\n\n独立取材审看覆盖原条及 aligned.mp4，独立观众审看只看了 02:13–02:29 的带声试剪。两者的原件、摘要、逐帧比对和本次打包记录见本次试剪目录 hall082/edit/conform.json。未做远程自动语音识别。"
if not review.exists():review.write_bytes((body+'\n').encode('utf8'))
assert review.read_text(encoding='utf8').strip()==body.strip()
print(folder,sha(review),len(record['refs']))