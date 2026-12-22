from hand_guide import *
import zipfile
notes=[
 dict(title='先看跑步，再看落地', items=[
 '连播开头看他跑向崖边。脚掌踩实，身体继续往前，最后一步缩短、下沉、蹬起。前脚踏上剑脊，后脚跟上，两膝顺势一弯。',
 '连播到 30.6 秒看他落上岩台。手跟着身体一起下落，接触岩台后屈肘，起身才去够剑。',
 '「跑步对照」和「手臂对照」都放慢到一半。左边是上次补拍时给模型的动作，右边是这版。']),
 dict(title='白模管到哪里',items=[
 '每只手用一个球标位置，前臂只保留固定长度。手指、掌心方向和手腕的细微动作由模型按受力自然处理。',
 '奔跑只给方向、速度感和起跳点。脚怎么迈、肩怎么转、手臂怎么摆，允许真人表演有变化。',
 'A、B 是无声的动作参考。连播沿用游戏原声。对照、配乐和真人故事板只供审看。'])]
edit={
0:('跑向崖边','他已经在跑。脚下踩实，身体越过支撑脚，手臂与对侧腿一起前摆。剑从身后追上来。'),
1:('压步蹬地','收短最后一步，膝盖弯下，后脚蹬离地面。前膝带起身体，让剑从脚下赶上来。'),
2:('两脚踩稳','前脚先踩住剑脊，后脚紧跟，双膝缓冲后才拉升。'),
3:('冲出悬崖','近处山岩向后掠过。镜头拉远，露出云海和脚下的落差。'),
6:('蓄力出掌','鬼婆抬起手臂向前发力。球只指示掌心大致位置。'),
18:('撑住岩台','手随身体下落，碰到岩台后屈肘、屈膝缓冲，再回头找剑。'),
19:('还差一点','逍遥踮脚，手伸向剑柄还差一点。手臂不再拉长，下一镜接卧房。')}
ticks=[.61,1.89,2.48,4.84,7.21,8.5,9.38,11.14,13.73,16.84,18.82,20.47,23.15,25.46,27.03,28.74,29.32,30.17,30.71,34.12]
guide=dest/'开场动作与实拍.md'
archive=entry/'opening-motion-v4.zip'
def standalone():
 page=read(white/'preview.json')
 page.update(title='S1 开场白模 · 起跑与手臂',tagline='新版待审。连播保留游戏原声。回到同步预览可看两段半速对照，左旧右新。',video=rel(dest/'joined.mp4'),notes=notes,links=[dict(label='开场动作与实拍',path=rel(guide))])
 frames=dest/'_internal/frames';frames.mkdir(parents=True,exist_ok=True)
 assert len(page['items'])==len(ticks)
 for i,(el,sec) in enumerate(zip(page['items'],ticks)):
  assert el['t']<=sec<el['end']
  pic=frames/('%02d.jpg'%(i+1))
  shutil.copy2(s/'proxy_frames'/('s%04d.jpg'%round(sec*24)),pic)
  el.update(image=rel(pic),flag='pending')
  if i in edit:el.update(title=edit[i][0],detail=edit[i][1])
 save(dest/'preview.json',page)
 return page
def package(page,src):
 guide.write_text("""# 开场动作与实拍 · 第四版待审

先按正常速度看一遍，再打开「跑步对照」和「手臂对照」。左边用上轮实际补拍的动作参考，右边用新版。两边以同一时刻为准，均为半速。对照只供审看。

## A · 起跑至水帘

人一入画就在赶路。脚踩下去，身体往前，后脚才离地。手臂与对侧腿自然配合。最后一步缩短，约 1.50 秒开始压低重心，1.70 秒离地。剑从后下方追到，两脚在约 2.30 和 2.38 秒先后落稳。屈膝受力，剑才抬头。鬼婆从背后追来，独自凌空。

跑步给出演员的方向、速度感和起跳位置。保留力度和连续性，步频、摆臂幅度、肩胯旋转和呼吸由表演决定。定妆和自然光看实拍参考。

## B · 躲避至落地

从水雾中同向穿出，绕柱、压低身位避石牙，最后一块落石逼他急转。剑尖斜擦而停，人因惯性被甩向岩台。连播约 30.67 秒手到岩台，肘膝弯曲卸力，回头、踮脚、够不到剑。接卧房。

一只手只留一个球。前臂定长，球指示接触位置，手腕、手掌和指节由模型自然表演。成片里需要正常的人手、前臂和布袖。不能把球、圆杆或白模材质拍进实景。

## 包内文件

- 「审看」有正常速度连播、两条无声长镜和两条半速对照。
- 「动作参考」仅含无声 A0、A1、B。A0 和 A1 前后接成同一个镜头，中间没有切镜。连播、标记、对照、截图和配乐均不上传。
- 「工程」含 Blender 源工程、生成脚本和相机数据。每秒 24 帧，A 为第 1 至 468 帧，B 为第 469 至 827 帧。新版待审，旧版剪辑保持原样。
""",'utf8')
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED)as pkg:
  pkg.write(guide,guide.name)
  for n in ['chase.blend','motion.py','camera.json']:pkg.write(s/n,'工程/'+n)
  for n in ['joined','A','B','stride','brace']:pkg.write(dest/(n+'.mp4'),'审看/'+dict(joined='连播',stride='跑步半速对照',brace='手臂半速对照').get(n,n)+'.mp4')
  for f in src:pkg.write(f,'动作参考/'+f.name)
  for n in ['arm_step_check.json','qc.json','blend_audit.json','blade_clearance.json']:pkg.write(s/n,'检查/'+n)
  for n,i in enumerate(page['images'][:3]):pkg.write(root/i['path'],'飞剑/'+str(n+1)+'_'+Path(i['path']).name)
 with zipfile.ZipFile(archive)as pkg:assert not pkg.testzip()
def update():
 src=material()
 assert read(s/'arm_step_check.json')['blender']==sha(s/'chase.blend')
 for tag in ['A','B','joined']:assert sha(dest/(tag+'.mp4'))==read(s/'qc.json')['sha'][tag]
 prep_pack()
 page=standalone();package(page,src)
 study=copy.deepcopy(prior(entry/'audio_preview.json')['motionStudy'])
 study.update(title=page['title'],description='先看开头 3 秒的跑步、起跳和踩剑，再看 30.6 秒撑地。两条对照都是半速，左旧右新。手上的球仅标位置。',clips=clips_for(page),approved=False,archive=rel(archive),images=page['images'])
 changes={
 'st1':('逍遥向崖边跑去，身体微向前倾，手臂随对侧腿前摆。长剑从身后赶上来。','脚掌踩稳，身体向前越过支撑脚，步子渐快。摆臂和呼吸随演员发力。'),
 'st23':('他在崖边收短最后一步，屈膝、蹬起。剑从身后追到脚下。前脚踩剑，后脚跟上，两膝一弯，剑载着他冲出悬崖。','起跳前双臂自然摆动。剑从下方接住双脚，前后脚依次落稳再拉升。'),
 'st24':(None,'鬼婆挥臂出掌。只控制掌风的起点与方向，手腕和手指随动作放松。'),
 'st25':(None,'落地时手跟着躯干走，接触岩台后屈肘卸力。回身伸手，够不到剑柄。')}
 board=prior(bp);summary={}
 for sh in board['scenes'][0]['shots']:
  if sh['id'] not in changes:continue
  action,detail=changes[sh['id']]
  if action:sh.update(action=action,beats=action)
  if sh['id']=='st25':
   sh['action']=sh['action'].replace('一掌撑住地面。','手掌触地，屈肘缓冲。')
   sh['beats']=sh['beats'].replace('一掌撑住地面。','手掌触地，屈肘缓冲。')
  sh['blocking']=(sh['blocking'] if sh['id']!='st1' else '')+detail
  sh['reviewOnly']=True
  summary[sh['id']]=sh['action']
 assert len(summary)==4
 compact(bp,board)
 for folder in folders:
  f=folder/'audio_preview.json';d=prior(f)
  d.update(motionStudy=study,tagline='第一场开场白模已更新，待审。故事板保留上版实拍画面，模型参考单列。')
  d['notes'][:2]=notes
  for note in d['notes'][2:]:
   note['items']=['这版调整了起跑、撑地和双手，故事板静帧沿用上一轮实拍。' if '补拍用同一台相机'in t else t for t in note['items']]
  for k,v in [('navigation','href'),('links','path')]:
   for n in d[k]:
    if rel(white) in n[v]:
     n[v]=n[v].replace(rel(white),rel(dest))
     if k=='navigation':n['label']='开场白模 · 逐段看动作'
  for n in d.get('downloads',[]):
   if n['file']=='opening-motion.zip':n.update(label='下载新版白模、对照与工程',file=archive.name)
  for item in d['items']:
   if item.get('chapter')=='s1' and item.get('shot')in changes:
    item['detail']=summary[item['shot']]
    item['note']='上版画面仅供审看。新版动作见「开场白模」。'+item['detail']
  compact(f,d)
 for f in [cc,nav]:
  d=prior(f);n=next(i for i in d['scenePreviews'] if i['id']=='s1-s1')
  assert n['path']==rel(white)
  n.update(title='S1 · 开场白模 · 起跑与手臂',path=rel(dest))
  compact(f,d)
 doc=prior(active);prev=doc['reviews'][0];assert prev['scene']=='s1'and prev['approved']
 doc.setdefault('history',[]).append(prev)
 doc['reviews'][0]=state=dict(scene='s1',status='awaiting_director',approved=False,submitted=False,revision=rel(s/'review.json'),shots=[dict(id=t,frames=num,fps=24,sha256=sha(dest/(t+'.mp4')))for t,num in [('A',468),('B',359)]])
 save(s/'review.json',dict(**state,reference=[dict(path=rel(f),sha256=sha(f))for f in src],reviewOnly=[rel(dest/(k+'.mp4'))for k in ['joined','stride','brace']],preview=rel(dest),previous=prev['revision'],checks=[rel(s/(k+'.json'))for k in ['qc','blend_audit','arm_step_check','blade_clearance']]))
 save(active,doc)
 f=drama/'README.md';t=keep(f).read_text('utf8')
 t=t.replace('**酒剑仙教御剑术（S58）**','5. 白模里的双手各用一个球标位置，前臂保持定长。落地和抓握只给接触时机与位置，手腕、手指和表情留给模型。跑步先检查落脚是否打滑、摆臂和腿是否协调、起跳前有没有下沉。步频和摆臂幅度允许自然变化。\n\n**酒剑仙教御剑术（S58）**')
 t=t.replace('。\n\n5. 白模','。\n5. 白模')
 t=t.replace('block_dream_v3','block_stride_v4').replace('逐段看动作与新剑','逐段看起跑与手臂')
 t=re.sub('A、B 动作已确认并完成正式拍摄。[^\\n]+','开场第四版白模待审。起跑重做了落脚、摆臂和压步蹬地，落地时手臂随身体下落。每只手用一个球标位置。两条半速对照左旧右新。上一版实拍剪辑保留在「5_剪辑」。卧房保留床尾内藏暗扣、齐平木板和一根竖杆。',t)
 f.write_text(t,'utf8')
 print('ready',rel(dest),archive.stat().st_size,flush=True)
if __name__=='__main__':update()

