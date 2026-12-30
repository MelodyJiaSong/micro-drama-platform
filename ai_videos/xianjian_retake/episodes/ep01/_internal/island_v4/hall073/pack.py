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
H=I/'hall073'
F=P/'ep01_hall073'
R=F/'_internal'
for dpath in [H,R,H/'frames']:dpath.mkdir(exist_ok=True,parents=True)
save=lambda f,x:f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups'][0]
def frame(v,k):
 c=cv2.VideoCapture(str(v));c.set(1,k);ok,x=c.read();c.release();assert ok;return x
def small(im,w=620):
 return cv2.resize(im,(w,round(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA)
base=R/'HallAct01';folder=base/'upload';folder.mkdir(parents=True,exist_ok=True)
refs=[]
def add(k,source,tag,title,role):
 idx=len(refs)+1
 path=folder/(f'{idx:02}_'+tag[1:].replace('图片','image').replace('视频','video').replace('音频','audio')+source.suffix)
 shutil.copyfile(source,path)
 r=dict(tag=tag,name=title,role=role,kind=k,path=path.as_posix(),sha256=sha(path),bytes=path.stat().st_size)
 if k=='image':r.update(zip(['width','height'],Image.open(path).size))
 if k=='video':r.update(width=960,height=540,duration=6)
 refs.append(r)
add('image',H/'master.png','@图片1','东廊广角空景','场景主图 · 只取左栏、右侧客房敞口与柱列关系')
for i in [1,2,3,4,5,7]:
 a=old['inputs'][i];assert sha(a['path'])==a['sha256'];add('image',Path(a['path']),f'@图片{len(refs)+1}',a['name'],a['role'])
add('image',H/'HallAct01.png','@图片8','东廊正拍机位空景','本镜背景 · 门洞深度、透视和位置，不取材质或打光')
add('video',H/'position.mp4','@视频1','东廊五人相对位置','白模视频 · 只取人物位置、入门顺序与遮挡，忽略形体、速度细节与光色')
a=old['inputs'][8];assert sha(a['path'])==a['sha256'];add('audio',Path(a['path']),a['tag'],a['name'],a['role'])
layout=H/'hall_set.blend'
space=dict(place='余杭客栈二楼东廊',layout=layout.as_posix(),sha256=sha(layout),mode='video',why='两人穿过同一门洞，前景有人转身让路。用同机位动态位置代替静态起幅，检查错身、遮挡与出画。',master=dict(tag='@图片1',layoutSha256=sha(layout),view='东廊',views={'东廊':refs[0]['sha256']},anchors=['左栏','右侧敞口','廊尾格窗']))
pre="""真人古装电影，余杭客栈二楼，清晨暖光从天井照上木廊，旧木红漆、透光窗纸。16:9 固定中广景，六秒一镜到底，下面三段是连续动作，不切镜、不推近。@图片1 定左栏右房的格局，@图片8 定本机位透视，右侧这间客房的门已经向里敞开。@视频1 只取五人相对位置、穿门顺序和遮挡，不照搬灰模形体、手脚、光色或僵硬运动。真人动作有惯性，落脚承重，衣摆随动。
画面起始从左到右是右肩搭白店巾@图片7的伙计李逍遥@图片2、婶婶@图片3、稍远的青衣随从@图片6、稍近的蓝巾随从@图片5、前景苗人首领@图片4。婶婶用@音频1的音色。"""
times=[0,33/24,73/24,136/24];shots=[];items=[]
pos=['逍遥靠左栏，婶婶站在他右边。首领在右前侧身朝左，双手垂下，两个随从一前一后留在中景。','婶婶转向右侧客人，首领把重心让到外侧，身旁留出通向门洞的空隙。','蓝巾先跨过右边门槛，青衣从后方跟入同一间房，首领始终留在廊上。']
acts=['婶婶压低声音埋怨，逍遥低头赔笑。首领听声瞥向她。蓝巾正拢袖，青衣侧耳听廊上动静，注意力各有去处。','婶婶一声“嘿”换上笑脸，边说边抬手引路。蓝巾看懂手势，松开袖口，先看门、再送肩，重心压到前脚，顺势迈步。青衣暂缓一步看同伴。','待蓝巾让出通路，青衣才收回视线，侧肩借步跟上。首领目送两人，视线落回逍遥，末尾肩膀朝左、手仍自然垂下。婶婶收手回身看左边的逍遥，他微低头等吩咐。最后约三分之一秒留呼吸。']
titles=['小声埋怨','转身迎客','错开入房']
for i,k in enumerate([10,62,106]):
 key=f's2_st{i+3}';a,b=times[i:i+2];still=R/(key+'.jpg');cv2.imwrite(str(still),cv2.imread(str(H/'frames'/f'{k+1:04}.png')))
 shots.append(dict(item=i+1,text=f'@视频1 {a:.2f}–{b if i<2 else 6:.2f}秒，'+pos[i]+acts[i],staging=dict(key=key,view='@视频1',positions=pos[i],contacts={p:'东廊地面' for p in ['逍遥','婶婶','首领']},range=[a,b if i<2 else 6])))
 items.append(dict(title=titles[i],detail=acts[i],chapter='s2',shot=key,t=a,end=b,image=still.as_posix(),photoAt=k/24,flag='pending',badge='Blender 预演',note=pos[i],subtitle=['婶婶「怎么才来啊？」','婶婶「嘿，几位客官，里边请！」',''][i],referenceUse='review-only'))
suf='0.05秒 婶婶「怎么才来啊？」\n1.38秒 婶婶「嘿，几位客官，里边请！」\n台词各说一次，仅婶婶开口。保留轻微衣料和脚步声，不加音乐、字幕、水印或图示。'
prompt=base/'prompt.txt';prompt.write_bytes('\n'.join([pre,*[r['text'] for r in shots],suf]).encode())
g=dict(id='HallAct01',title='东廊迎客 · ST3–ST5 连续拍摄',seconds=6,inputs=refs,space=space,prefix=pre,suffix=suf,shots=shots,promptPath=prompt.as_posix(),promptSha256=sha(prompt))
vid=R/'preview.mp4'
nav=[dict(label='对照 071 正片',href=f'/episode-preview?path={P.as_posix()}/ep01_inn071_cut&v={d["sha256"][:12]}&scene=s2&shot=st3'),dict(label='S2 问题记录',href=s.url)]
q=dict(title='仙剑奇侠传 · 东廊迎客',tagline='073 · Blender 表演预演，沿用 071 原声 · 一条候选，未出片',lang='zh',video=vid.as_posix(),sha256=sha(vid),duration=136/24,items=items,chapters=[dict(id='s2',title='S2 东廊迎客',t=0)],navigation=nav,seedance=dict(cutSha256=sha(vid),model='Seedance 2.5',format='16:9 · 720p · 6 秒连续镜头',groups=[g]))
print(check(q,spatial=True));save(F/'preview.json',q)
qq=copy.deepcopy(q);qq.pop('video');qq['audio']=(R/'screen.m4a').as_posix();qq['sha256']=qq['seedance']['cutSha256']=sha(qq['audio'])
for i,row in enumerate(qq['items']):
 row.pop('referenceUse');row['video']=refs[-2]['path'];row['videoStart']=row['t'];row['videoEnd']=row['end']
 still=R/f'pos{i}.jpg';cv2.imwrite(str(still),frame(H/'position.mp4',round(row['photoAt']*24)));row['image']=still.as_posix()
qq['cues']=[dict(t=.05,end=1.25,who='婶婶',text='怎么才来啊？'),dict(t=1.38,end=3.3,who='婶婶',text='嘿，几位客官，里边请！')]
print(check(qq,spatial=True));save(F/'audio_preview.json',qq)
print(sha(vid),sha(prompt),sha(R/'context.mp4'))
