from pathlib import Path
import sys,copy,zipfile,os,shutil,hashlib,re
s=Path(__file__).resolve().parent;sys.path.insert(0,str(s.parent/'flight_real'))
from prep import *
s=Path(__file__).resolve().parent; oldm=s.parent/'motion_abyss'
dest=ep/'previews/block_stride_v4'
folders=[ep/'previews'/n for n in ['abyss_review_s1','abyss_review_s1_s6','abyss_photo_review']]
entry=folders[0];active=drama/'_internal/motion_reviews.json'
def keep(f):
 d=s/'before'/f.relative_to(drama)
 if not d.exists():d.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,d)
 return d
def prior(f):return read(keep(f))
def material():
 q=read(s/'qc.json');assert sha(s/'chase.blend')==q['sha']['blend'] and not any('freeze_start'in v or 'black_start'in v for v in q['measure'])
 assert q['same_decoded_frame_count']==827
 p=read(s/'arm_step_check.json');assert p['camera_max_delta']==0 and len(p['contact'])==6
 assert read(s/'blend_audit.json')['fps']==24
 clips=[s/'A0.mp4',s/'A1.mp4',dest/'B.mp4']
 assert all(f.exists()for f in clips)
 assert all(sha(f) not in read(reg)['review']for f in clips)
 return clips
def prep_pack():
 src=material()
 base=prior(pp)
 early='他已经在快速奔跑。躯干微前倾，双肩随左右脚交替反转，支撑足踏实，后脚蹬离。临崖收短一步，压低重心，蹬起再屈膝落剑。'
 plain='双手自然随动作变化，小臂长度稳定。腕部随惯性回弹，每根手指自然分开或弯曲。'
 for j in base['content']['scenes'][0]['groups']+base['content']['scenes'][0]['shots']:
  k=j['id'].split('_')[-1]
  if k not in ['g1','g3','st1','st23','st24','st25']:continue
  if k in ['g1','g3']:
   for r0 in j['refs']:
    if r0['kind']!='video':continue
    r0['path']=rel(src[int(r0['key'][1])-1]);r0['role']='动作与机位。球只标位置，不约束手型。'
   line='视频里末端的球只标示手的大致位置。用自然的人手和有肌肉的前臂替换引导形状，画面里没有球、圆棒、拳套或腕部接缝。腕掌方向、指节开合随受力自然表演。'
   if k=='g1':
    line+='起跑段只参考前进方向与离地时机，步频、摆臂和放松的手型由演员自然发挥。'+early
    j['text']=j['text'].replace('逍遥在松林尽头蹬地一跃。','松林尽头，他一跃而起。').replace('青年两只黑色靴子一前一后实实压住一把长剑','踏上剑后，两只黑色靴子一前一后实实压住一把长剑')
   else:
    line+='撑地时先屈肘缓冲，手掌受力后再松开。够剑只给伸手未及的结果，五指自然舒展。'
   j['text']=j['text'].replace('动作预演视频仅作动作时序表，沿用机位轨迹、人物站位和速度。','预演仅引导大动作、站位与相机。').replace('\n表演：','\n'+line+'\n表演：')
  else:
   lead=('重心微向前，脚踏实后蹬离地面，肩胯反向自然摆动。' if k=='st1'else '收短一步再蹬地。' if k=='st23' else '')
   j['text']=j['text'].replace('\n表演：','\n'+plain+lead+'\n表演：')
  assert not shot_pack.model_problems(j,'seedance2.5')
 print('proposed',[(j['id'],len(j['text']))for j in base['content']['scenes'][0]['groups'][:2]],flush=True)
 assert read(pp) in (prior(pp),base);save(pp,base)
def clips_for(page):
 items=page['items']
 def clip(name,label,lo,hi,note):
  return dict(video=rel(dest/(name+'.mp4')),label=label,duration=hi-lo,note=note,items=[dict(i,t=i['t']-lo,end=i['end']-lo)for i in items if lo<=i['t']<hi])
 clips=[clip('joined','连播',0,827/24,'游戏原声'),clip('A','A 起跑与追击',0,19.5,'无声动作参考'),clip('B','B 落地与够剑',19.5,827/24,'无声动作参考')]
 for key,label,frames,tags in [
 ('stride','跑步对照',150,[(0,'跑动','看支撑脚和对侧手臂。'),(35,'最后一步','脚踩稳，身体往下沉。'),(41,'起跳','后脚蹬离，前膝抬起。'),(55,'踩剑','前脚接剑，后脚跟上。')]),
 ('brace','手臂对照',230,[(0,'失去平衡','剑停在侧壁，身体往前。'),(19,'落地前','小臂不再提前拉长。'),(24,'撑地','球落到岩台，屈肘卸力。'),(76,'伸手','球只标示手伸向哪儿，手型留给真人表演。')])]:
  new=[]
  for j,(a,l,d)in enumerate(tags):
   new.append(dict(t=a/12,end=tags[j+1][0]/12 if j+1<len(tags)else frames/24,chapter='a'if key=='stride'else'b',flag='pending',title=l,detail=d))
  clips.append(dict(video=rel(dest/(key+'.mp4')),label=label,duration=frames/24,items=new,note='半速 · 左旧右新 · 只供审看'))
 return clips

