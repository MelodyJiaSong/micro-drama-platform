from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
from tools.production_checklist import ProductionChecklist,STATE,PAGE
from tools import video_review as vr
import shutil
L=I/'lotus_lab129';N=E/'previews/ep03_lotus_lab129'
source=N/'preview.json';certificate=L/'pregeneration.json'
c=ProductionChecklist();owner=D.resolve();state=owner/STATE
assert c.owner(source)==owner
assert sha(source)==read(certificate)['source']==read(L/'browser.json')['source']==read(L/'observer.json')['source']
assert '三组均无足以阻止试拍的确定冲突'in read(L/'observer.json')['conclusion']
assert read(L/'browser.json')['missing']==[]and len(read(certificate)['changes'])==9
assert sha(N/'review.mp4')==read(L/'audio.json')['sha']==read(source)['sha256']
old=read(I/'lotus_photo127/evidence.json')
ev={}
def record(k,note,files,inherit=False):
 valid=list(dict.fromkeys([Path(x).as_posix()for x in files]+(old[k]['evidence'] if inherit else [])))
 assert all(Path(f).is_file()for f in valid)
 ev[k]=dict(note=note,evidence=valid)
record('vision','本批仅 S34 st17，一位急于过阵的少年意外发现自己被荷叶带走。先低头，看到柱子掠过才惊喜，目标和方向不变。',[D/'README.md',source,certificate])
record('story','M019 脚与叶脉相对静止，M020 参照柱脚判断移动，M021 入柱林。其余段落不在本批，取符插图已修订。',[source,L/'continuity.json',L/'observer.json'])
record('dialogue','本镜使用原句「这荷叶自己会动！」，不改词、声线和对白时间。其余三句已补回原拍声音，均不申请生成。',[L/'audio.json',source,H/'fullbed-asr.json'])
record('audience','独立观众按新版完整80镜静帧盲读，复看19到21镜及三方案，未发现阻止这一个镜头试拍的冲突。符纸可辨。对后段因果与标记的疑问保留，不等于整段通过。',[L/'observer.json',source])
record('truth','沿用实机中青叶与载人褐叶的功能区分。试拍仅考察褐叶移动时的室外水面、柱位和人物反应。',[L/'continuity.json',L/'reopen.json'],True)
record('filming','80机位反查。试拍3条仅拍同一位置同一反应，M019 与 M021 为相邻切点依据，四秒含剪辑余量。只放行该镜试验，等实际回片复核。',[certificate,L/'final-inspect.jpg',L/'observer.json',N/'_internal/calibration.json'])
record('assets','A与B仅差一张位置图，C按同一机位重建实景。三组人物、声线、褐叶、包、刀一致。简模空景全部留在本地。445份输入文件核对通过。',[L/'served.json',L/'browser.json',L/'water-020.png',L/'water-general.png',certificate,N/'_internal/appearance.json'])
record('audio','试拍范围只有原来已放行的 M020。时间线、台词、音色和该镜的声音不变。全段另三句沿用原记录豁免，已回填同期对白并由制作侧复听，不声称用户新听审。',[L/'audio.json',H/'fullbed-asr.json',I/'lotus_photo127/production_checklist.json',L/'browser.json'])
record('release','用户同意先比较同一镜的三种输入。S34 st17，Seedance 2.5，16:9，720p，各4秒。只准备此批资料供核对。尚未授权提交，禁止沿用既往确认。',[certificate,source])
assert set(ev)=={z['id']for z in c.spec['items']}
write(L/'evidence.json',ev)
inputs=[source,L/'evidence.json',certificate,N/'full.blend',N/'_internal/appearance.json',N/'_internal/calibration.json',L/'browser.json',L/'served.json',L/'observer.json',L/'continuity.json',L/'reopen.json',L/'audio.json',L/'water-general.png',L/'water-020.png',L/'charms-box.png']
if not read(state)['inputs'].get(source.as_posix()):
 assert sha(state)=='4fefa58091b22a3f466b52349e527673f25c3dfa6cc915bd1b55a16a54696501'
 (L/'prior127').mkdir(exist_ok=True)
 for name in (STATE,PAGE):
  dest=L/'prior127'/name
  if not dest.exists():shutil.copyfile(owner/name,dest)
  assert sha(dest)==sha(owner/name)
 c.bind(owner,[p.as_posix()for p in inputs])
for k,item in ev.items():
 assert read(state)['inputs'][source.as_posix()]==sha(source)
 if read(state)['items'][k]['status']!='complete':
  evidence=item['evidence']
  if k=='audio':
   # The historical checklist documents the origin only. Check actual listening and sync records directly.
   evidence=list(dict.fromkeys([f for f in evidence if Path(f).name!=STATE]+old['audio']['evidence']))
  c.complete(owner,k,evidence,'Codex · 129 · 单镜材料核验',item['note'])
  print(k,flush=True)
c.gate(source)
print('READY',sha(state),flush=True)