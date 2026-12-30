from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn054')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn053_cut/preview.json')
src=Path(d['video'])
master=I/'inn046/mix.wav'

from tools.scene_review import Scene
ep=P.parent
def take(scene,part,role,archive=None):
 p=next((ep/f'scenes/s{scene}').glob('*/*/renders/*'+part+'/generation.json'))
 m=dict(take=p.parent.as_posix(),role=role)
 if archive:m['archive']=archive
 return m
v=read(P/'ep01_inn053/preview.json')['seedance']
b=v['groups'][4]
bg=dict(label='B05 · s3_st3',role='柱外院景来自上一镜 st7，实际取自 B05 补拍素材',video=read(I/'inn053/B05/video.json')['file'],prompt=b['promptPath'],refs=b['inputs'],model=v['model'],spec=v['format'])
green=read(I/'rim/finish/voices.json')[-2]
c5=read(ep/'audio/preview/j39_yuhang/_internal/C5-asset.json')
voice=dict(label='C5 · 青衣随从',role='沿用原声声样补录，句尾“了”取自同期声。',refs=[
 dict(tag='原声',role='Seedance 试音声样',kind='audio',path=Path(c5['source']).as_posix(),sha256=c5['sha256']),
 dict(tag='补录',role='对白素材',kind='audio',path=green['source'],sha256=green['file'])])
def issue(n,uid,shots,problem,solution,materials,origin='user'):
 return dict(id=uid,shots=[f's{n}_st{s}' for s in shots],problem=problem,solution=solution,materials=materials,state='edited',origin=origin)
old=next((ep.parents[1]/'2_世界观人设/characters/c1_李逍遥/_internal/recast_X48/before').rglob('c1_李逍遥_views.png'))
issues={
 2:[issue(2,'gaze',[5],'首领突然盯住逍遥，打断了婶婶迎客的动作','删去从 st12 借来的 37 帧特写，接回婶婶收手转身的动作。补回 13 帧后，全片缩短 1 秒。',[
 take(2,'4fdf4c92','删去的特写取自 st12，李逍遥三视图按原指纹找回。',{'@图片3':old.as_posix()}),take(2,'614cc374','保留迎客全景，取同组的转身动作衔接。')])],
 3:[issue(3,'foot',[5],'脚底悬空，落脚处看不到承托物','酒剑仙抬脚时切至逍遥的反应，收腿后再回双人景，避开不成立的落脚动作。',[take(3,'dee21829','双人景与逍遥的反应取自同一条。')]),
 issue(3,'knock',[5],'没有踩到木头，却响了两声','两声木响在原片里就有。只衰减这两处瞬间的撞击声，保留酒剑仙的对白和环境底声。',[take(3,'dee21829','木响与对白录在同一条音轨里。')]),
 issue(3,'post',[8,9],'酒剑仙身后的圆柱看成了门框','用 st7 的院景补出柱子右侧的空间，调整柱身明暗。st8 和 st9 是同一条连续画面，两个镜头一起处理。',[take(3,'601435a6','原片的柱子右侧没有露出院景。'),bg])],
 4:[issue(4,'blue',[17],'“不必了，咱们自己有带酒”的声音不像蓝巾随从','改用蓝巾随从单镜原声，保留整句和原来的字幕，与前面“拿走拿走”对听。',[take(4,'0465a17d','修改前的组镜原声'),take(4,'049b631c','修改后采用的单镜原声')])],
 5:[issue(5,'green',[1],'“从苗疆一路赶到这儿来”的音色变了','换回用青衣随从 Seedance 声样补过的整句，句尾保留原片的“了”。',[take(5,'d8cbc2ff','原来的同期对白'),voice])]}
for n,rows in issues.items():
 s=Scene('xianjian_retake','ep01',f's{n}')
 if s.rounds: continue
 name=d['chapters'][n-1]['title'].split(' · ',1)[-1]
 s.append(dict(title='客栈修订 054',name=name,before='ep01_inn053_cut',after='ep01_inn054_cut',issues=rows))
 print(s.url)

