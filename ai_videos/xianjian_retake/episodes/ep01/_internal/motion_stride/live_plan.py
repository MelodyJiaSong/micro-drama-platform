from hand_guide import *
t=s/'live'
selected=['ep1_s1_g1','ep1_s1_g3']
auth='ok可以，出片把，告诉seedance细节他来处理'
if __name__=='__main__':
 t.mkdir(exist_ok=True)
 state=read(active);d=state['reviews'][0];assert d['revision']==rel(s/'review.json') and d['scene']=='s1'
 assert all(sha(dest/(r['id']+'.mp4'))==r['sha256'] for r in d['shots'])
 refs=material()
 assert [sha(v) for v in refs]==[x['sha256']for x in read(s/'review.json')['reference']]
 if not (t/'approval.json').exists():
  for a in [pp,active,s/'review.json',drama/'production_checklist.json',drama/'production_checklist.md',bp,cc,nav,reg]:
   if not a.is_file():continue
   f=t/'before'/a.relative_to(drama);f.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(a,f)
  save(t/'approval.json',dict(at=stamp(),message=auth,scope='S1 第四版开场白模，A 与 B 两条 720p 实拍。沿用获准声音和卧房，仅内部审看。',material=d['shots'],references=read(s/'review.json')['reference'],preview=rel(entry/'audio_preview.json'),prior=rel(old/'confirmation.json')))
  st=dict(approved=True,status='approved',approval=rel(t/'approval.json'))
  d.update(st);save(active,state)
  vt=read(s/'review.json');vt.update(st);save(s/'review.json',vt)
 a=read(t/'before'/pp.relative_to(drama))
 for j in a['content']['scenes'][0]['groups']:
  if j['id'] not in selected:continue
  text=j['text']
  text=text.replace('视频里末端的球只标示手的大致位置。用自然的人手和有肌肉的前臂替换引导形状，画面里没有球、圆棒、拳套或腕部接缝。腕掌方向、指节开合随受力自然表演。','只借预演的空间路线和关键发力时机。球形末端仅标注位置，实拍中换成自然的人手，前臂长度稳定。全身的微小动作、手腕转动、指节开合、表情和衣料的惯性细节请自行自然发挥，无须逐帧模仿。成片不出现球、杆或关节接缝。').replace('双肩随左右脚交替反转，支撑足踏实，后脚蹬离。','脚下有抓地力，摆臂轻松。').replace('松林尽头，他一跃而起。','松林尽头，他靠自己的腿蹬地跃起，双脚先离开崖面。').replace('撑地时先屈肘缓冲，手掌受力后再松开。够剑只给伸手未及的结果，五指自然舒展。','人落到岩台，手随身体一起下落，触地后自然屈肘缓冲。伸手够不到剑，距离始终差一点。')
  assert '自行自然发挥' in text
  j['text']=text
  assert not shot_pack.model_problems(j,'seedance2.5')
 assert read(pp) in [read(t/'before'/pp.relative_to(drama)),a];save(pp,a)

