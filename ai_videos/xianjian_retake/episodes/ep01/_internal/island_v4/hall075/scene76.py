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
V=W/'HallAct01'
Y=W/'edit'
T=P/'ep01_hall076_cut'
L=P/'ep01_hall076_pair'
def ff(*args):
 sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','5',*map(str,args)],check=True)
def snap(file,t,img):
 ff('-ss',t,'-i',file,'-frames:v','1','-q:v','2',img)
def samples(file,t=0,length=9):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-ss',str(t),'-i',str(file),'-vn','-t',str(length),'-ac','1','-ar','24000','-f','f32le','-']),np.float32)
def envelope(x):
 return (10*np.log10(1e-10+np.mean(x[:len(x)//1200*1200].reshape(-1,1200)**2,axis=1))).round().astype(int)
def waves(name,x):
 z=envelope(x)
 print(name,' '.join(f'{k//20}.'+''.join('·▁▂▃▄▅▆▇█'[min(8,max(0,(int(i)+50)//5))] for i in z[k:k+20]) for k in range(0,len(z),20)))
from tools import video_review as vr
g=read(F/'preview.json')['seedance']['groups'][0]
a,b,c=[copy.deepcopy(s.latest[i]) for i in ['hall-reaction','hall-cut-pose','hall-listener']]
assert 'hall-set-match' not in s.latest
assert read(B/'0.json')['receipt']['submit_id']==read(V/'video.json')['sid']
assert sha(V/'original.mp4')==read(V/'video.json')['sha']
assert read(T/'preview.json')['sha256']==read(Y/'verified.json')['sha256']
first=dict(label='HallAct01 · 9 秒原条',role='实际生成原声，未进入试剪音轨',model='Seedance 2.5',video=(V/'original.mp4').as_posix(),prompt=g['promptPath'],refs=g['inputs'],spec='720p · 16:9 · 9 秒 · 回执 360 积分')
joined=dict(label='076 · 含前后衔接',role='整集 02:13–02:29 · 保留 071 原声',model='076 试剪',video=(Y/'review.mp4').as_posix(),refs=[],spec='16 秒')
orig=next(m for m in c['materials'] if m['label'].startswith('R02'))
for x in [a,b,c]:
 x['materials']=[joined,first,orig]
 x['state']='edited'
 x['groups']=[]
a.update(solution='已换成同一条中广景。蓝巾整袖、看手势后先入房，青衣等空隙再跟上。婶婶转身引路时沿用 071 的迎客声，回片漏说的台词得以保留。待看试剪。')
a['analysis'].update(evidence='076 第 3272–3487 帧，原条与试剪可听见对白差异。原条没有完整说出“嘿，几位客官，里边请”，这时口部大多转出画面。')
b['solution']='已把 ST3、ST4、ST5、ST6 连起来，首领不再在切点从抱臂跳成垂手。02:25.33 转身处的背景与人物接点另列 07。'
b['analysis']['evidence']='原 02:17.42 和 02:22.00 两处均在同次拍摄内。没有使用抱臂的旧条。'
c['solution']='首领先目送随从，婶婶交代时转回来，短暂低头后再抬眼看伙计。保留 071 原声，后半段画面延后约 6 帧对齐台词。待看试剪。'
c['analysis']['evidence']='076 的 02:22–02:25.33。实际转头和垂眼可见，眼神是否准确落在婶婶身上仍需观众判断。'
e=dict(id='hall-set-match',state='pending',origin='review',shots=['s2_st7','s2_st8'],groups=['HallJoin01'],materials=[joined,first,orig],problem='02:25.33 婶婶转身切回旧片。廊尾由近墙变成长廊和楼梯，右侧门扇、逍遥的抬头和首领肩线也有跳变。',solution='本版保留转身切点和双人位置，未插入无声盯人或钱袋近景。优先在同一个东廊布景里续接婶婶走远至首领叫“小二”的动作，先对照旧片校准门、楼梯、店巾和转肩。仅作候选，未提交。',analysis=dict(cause='新条依照 074 的机位空景搭成近墙与敞门。接回的 R02 用了不同的廊尾、栏杆和门扇，人物在转身期间站姿也有差异。',precheck='074 的 11 秒衔接处在生成前已被标为风险。当时只通过表演审看，沿用已确认的空景后，切点仍不能保证空间连续。',miss='检查了新一组内部的共享布景，未把外侧保留镜头的可见固定物和角色姿态对齐作为本组通过的必要条件。',prevention='重拍包连同保留镜头的首尾对照审看。相邻空景结构冲突时先校准，人物交接要从手、头到身体一起核对。',decision='本轮不增加通用测试。',rationale='TC-0061 只覆盖明确的姿态冲突，无法从不同透视下的图像判断廊尾是否换了布景。等有可跨剧复用的同一机位锚点判据再增加。',evidence='第 3487→3488 帧，对比 HallAct01 尾段和 R02 第 89 帧。旧备选中可用的近景带钱袋、开口或凝视，会引入其他错误。'))
s.append(dict(title='076 · 东廊迎客回片与整集试剪',name=s.name,before='ep01_inn071_cut',after=T.name,storyboard=F.name,issues=[a,b,c,e]))
now=Scene(*s.key)
print(now.codes,now.url)

