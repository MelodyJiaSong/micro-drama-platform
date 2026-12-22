from card34 import *
from sheet import data
from study import commit,portable,ref,female,eye,male
def publish_base():
 assert sha(src)=='26d96d700b82dc823d11dddcb57b0e5903b7d4bbabbcc239dcc0b5275c9df623'
 j=read(work/'job.json');assert j['status']=='stored'and j['sha']==sha(video)
 transcript=read(work/'transcript.json')
 assert transcript['actual_transcription']['text']=='我叫赵灵儿，你呢？'
 newaudio=work/(role+'_ZL10.mp3')
 assert transcript['source_sha256']==sha(newaudio)
 assert sha(video)==read(work/'angles.json')['source']
 og=li/'views'/(role+'_audio.mp3')
 put(portrait,li/(role+'.png'))
 def angle(s):return work/'views'/f'{role}_{s}.png'
 for k in ['front','side','back','views']:put(angle(k),li/'views'/angle(k).name)
 assert compose(li/'views',role)['status']=='current'
 put(video,li/f'{role}_turntable.mp4')
 obj=read(cc);c=card(obj)
 links=read(nav);links['casting']['c34']['label']='赵灵儿 · 已选 ZL10 · 查看历次选角'
 if c.get('audition')and c['audition']['path']!=rel(video):c['previousAudition']=c['audition']
 c['audition']=dict(label='ZL10 A · 转身试镜',path=rel(video),text='我叫赵灵儿，你呢？',seconds=7,model='seedance2.5',sha256=sha(video))
 c['summary']='ZL10 · 乌发双髻，白珠花配淡蓝飘带。白交领、白宽袖，宝蓝暗花长比甲从肩头垂至膝上，侧面开衩，配白束脚裤和蓝边布鞋。'
 c['screenTestAudio']=rel(newaudio)
 c['images']=[ref(angle('views'),'ZL10 A · 正侧背'),ref(src,'ZL10 · 选角原照'),ref(portrait,'ZL10 A · 全身定妆')]+[ref(angle(k),'ZL10 A · '+v)for k,v in [('front','正面'),('side','侧面'),('back','背面')]]
 c['evidence']='年轻、清亮、亲切。问到「你呢」时，看对方的反应。关联分镜仍保留此前造型。'
 if not c.get('studies'):c['studies']=female()
 for f in [nav,cc]:backup(f)
 commit(nav,links);commit(cc,obj)
 md=li/(role+'.md');backup(md)
 txt(md,f"""# 赵灵儿 · 仙灵岛少宫主 · ZL10

{c['summary']}

她拦在逍遥前面，先看姥姥的眼睛。听见他只把这件事叫作恩情，才把眼神收回来。

**说话方式**　年轻、清亮、亲切。问到「你呢」时，看对方的反应。

> 我叫赵灵儿，你呢？

[选角原照](../_internal/casting/G189/v8/ZL10.png) · [正侧背三视图](views/{role}_views.png) · [竖屏转身试镜]({role}_turntable.mp4) · [游戏对照](_internal/game.png)

[人物卡与表情对照]({homepage}&deck=locals&id=c34) · [原声音参考](views/{role}_audio.mp3) · [本次试镜同期声](_internal/recast_ZL10/{role}_ZL10.mp3)

已选 ZL10 是 A 版的原型。表情与新造型只供选角审看。B、C 暂不替换已选造型。前期故事板仍保留旧造型。
""")
 rd=show/'README.md';backup(rd)
 txt(rd,rd.read_text(encoding='utf8').replace('赵灵儿 Z75','赵灵儿 ZL10').replace('三位的竖屏试装均为静帧剪辑，保留早期试镜原声。','灵儿的 ZL10 原版有 7 秒竖屏转身试镜，用原声样作声音参考。'))
 home=chars/'_internal/casting/G189'
 for index in [home/'index.json',home/'v10/_internal/index.json']:
  indexdata=read(index);row=indexdata['roles'][0];assert row['character']==li.name
  if indexdata.get('edition','v10')!='v10':continue
  row['caption']='已选 ZL10 · 保留 Z75 与 ZB、ZF、ZL 历次照片 · 点「并排看」对比'
  for item in row['options']:
   if item['code']=='ZL10':
    assert item['sha256']==sha(src)
    item['trait']='已选 · 晴光扑面'
   if item['code']=='Z75':item.update(trait='前版定妆',note='上一版造型，宝蓝暗花长比甲与白宽袖。')
  row['options'].sort(key=lambda o:o['code']!='ZL10')
  backup(index);save(index,indexdata)
 files=[src,portrait,video,angle('views'),newaudio,og]
 decision=dict(character=role,selected='ZL10',version='A',source=rel(src),sha256=sha(src),decision='用户已选 ZL10。附加试装只供比较，等待用户选择。',time=ts(),audition=c['audition'],artifacts={rel(f):sha(f)for f in files})
 save(work/'decision.json',decision);put(work/'decision.json',home/'selected/ZL10/selection.json')
 print('base',role,len(c['shots']))
def study_both(fem):
 first='c34'if fem else 'c1'
 three=[data(fem,k)for k in 'ABC']
 total=dict(label='完整人物卡',pictures=[ref(s[5].with_suffix('.jpg'),s[2]+' · '+s[1]) for s in three])
 rows=[total]
 if fem:
  for n in [0,1,2,3,4,5,6,7]:
   title=['定妆近照','正侧背全身','平静','好奇','喜悦','警觉','委屈','护人'][n]
   rows.append(dict(label=title,pictures=[ref(s[3][n],s[2]+' · '+title)for s in three]))
  result=dict(title='赵灵儿 · ZL10 三版试装',note='A 沿用 ZL10 原照，B 和 C 微调眉眼、脸廓与发饰。可按表情对照，也可点开整张人物卡。下方 7 秒视频只对应 A，关联分镜仍为早期造型。',groups=rows)
  zipfile=work/'compare/ZL10_ABC.zip'
 else:
  result=male();rows+=result['groups'];result['groups']=rows
  result['note']='点开整张人物卡，或按角度和情绪横向比较。留意笑起来时眼睛睁开的程度和眼下肤色。下方视频仍是调整前的 X48。'
  zipfile=eye/'X48_ABC.zip'
 portable(rows,zipfile)
 inventory={r['path']:sha(root/r['path']) for row in rows for r in row['pictures']}
 from zipfile import ZipFile
 with ZipFile(zipfile)as archive:
  assert archive.testzip()==None
  assert len(set(archive.namelist()))==len(archive.namelist())==len(inventory)
 save(zipfile.with_suffix('.json'),dict(mode='review_only',time=ts(),card=first,files=inventory,sha256=sha(zipfile)))
 doc=read(cc);card(doc,first)['studies']=result;commit(cc,doc)
 print(first,len(inventory),len(rows),zipfile.stat().st_size)
if __name__=='__main__':
 if 'base'in sys.argv:publish_base()
 if 'li'in sys.argv:study_both(False)
 if 'zhao'in sys.argv:study_both(True)

