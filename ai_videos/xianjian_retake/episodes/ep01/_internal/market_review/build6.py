from assets6 import *
from viewer import ask
from editing import write_caps
folder=a/'plates'
def art(name):return folder/(name+'.png')
def frame(name,t):
 f=art(name);assert f.is_file(),f
 return dict(t=sec(frames(t)),original=rel(f),image=rel(f),referenceUse='review-only')
bgalt={14:('gate','客栈门外与门槛'),23:('port','石堤、短桥和远船'),60:('shore','滩头与木栈桥'),61:('woods','林道与树根'),74:('guanyin','观音莲台')}
props={12:'破天锤',13:'乌黑药丸',16:'五张灵符',17:'长身佩刀及木鞘',18:'绿叶小妖',19:'深青叶精',20:'忘魂花与布囊',21:'随身红果',22:'气疗术光带走势',23:'阵眼石像',24:'雪莲子',25:'断裂的破天锤'}
def links(n,j,sh,row):
 z=int(sh['background'][2:])
 if n==25 and j>2:z=32
 if n==33 and j==11:z=62
 if n==31 and j in (3,4):z=60
 if z in bgalt:
  key,name=bgalt[z];refpics=[ref(art(key),name)]
 else:refpics=[ref(place(z),place(z).stem.split('_')[-1])]
 if (n,j)in [(34,2),(35,3),(35,5),(36,2),(37,1)]:refpics.append(ref(ci('mazeleaf'),'载人厚叶'))
 cast=sh['cast'][:]
 if (n,j)in [(21,3),(31,5)]:cast=['李逍遥']
 if n==21 and j==4:cast+=['李逍遥'];refpics.append(ref(place(55),'曾伯兵器铺'))
 if n==31 and j==2:cast=['张四']
 if n==33 and j==1:cast=[]
 if n==18 and j==16:cast=['方老板']
 if n==29 and j==1:cast=['摇绳小弟']
 for person in cast:
  assert person in names
  for r in names[person]['images'][:2 if person=='李逍遥'else 1]:
   refpics.append(ref(root/r['path'],person,'人物定妆'))
 idx=[]
 if (n,j)in [(24,6),(25,4)]:
  for r in names['苗人头领']['images'][:1]:refpics.append(ref(root/r['path'],'苗人头领','人物定妆'))
  if n==24:refpics.append(ref(place(32),'二楼客房门外','场景'))
  if n==25:refpics.append(ref(root/names['蓝巾随从']['images'][0]['path'],'蓝巾随从','人物定妆'))
 if n==21 and j in (3,4):idx=[17]
 if n==27:idx={1:[12],2:[12],5:[12,13],6:[13],7:[13],8:[13],9:[12]}.get(j,[])
 if n==32:idx={1:[20,21],2:[18],3:[18,20],4:[18,20],5:[17],6:[21],7:[18],8:[22],9:[17],10:[18]}.get(j,[])
 if n==33:idx={1:[18,19],2:[17,21],3:[19,21],4:[17],5:[],6:[18],7:[],8:[22],9:[17,19],10:[19]}.get(j,[])
 if n==34:idx={3:[23],4:[12,23],5:[24]}.get(j,[])
 if n==35:idx={1:[23],2:[12,23],4:[12,23]}.get(j,[])
 if n==36:idx={3:[23,12],4:[23,12],5:[16]}.get(j,[])
 if n==37:idx={1:[12,23],2:[12,23],3:[25],4:[25]}.get(j,[])
 for v in idx:
  refpics.append(ref(art('dao')if v==17 else obj(v),props[v],'术法示意'if v==22 else '道具'if v not in (18,19)else '妖物'))
 for h,r in enumerate(refpics,1):r['tag']='@图片'+str(h)
 row['referencePacks']=[dict(key=sh['key'],kind='main',label='候选参考 · 未提交',images=refpics)]
def build(k):
 w=dat(k);w.mkdir(exist_ok=True);q=original(k)
 by={(int(i['chapter'][1:]),int(i['shot'][2:])):i for i in q['items']};raw=copy.deepcopy(by)
 def one(n,j,f=0):return copy.deepcopy(raw[n,j]['frames'][f])
 def at(pair,pct):return sec(frames(by[pair]['t']+(by[pair]['end']-by[pair]['t'])*pct))
 def sequence(n,j,*arr):
  words=[]
  for entry in arr:
   pct,v=entry
   t=at((n,j),pct);r=frame(v,t)if isinstance(v,str)else one(*v);r['t']=t;words.append(r)
  by[n,j]['frames']=words
 def desc(n,j,title,note):
  by[n,j].update(title='st%d · '%j+title,detail=note)
 q.update(navigation=[],links=[],tagline={3:'河口有人见过仙女，也有人认出了逍遥的眉眼。',4:'走时她还在催他买虾，回来时，床上的人已经叫不醒了。',5:'张四只敢送他到岸边。再往里，连脚下的路都要自己找。'}[k])
 if k==3:
  sequence(18,2,(0,(18,2)),(.69,(18,1)))
  sequence(18,4,(0,(18,4)),(.62,(18,8)),(.82,(18,4)))
  sequence(18,16,(0,(18,14)),(.51,(18,16)))
  sequence(19,7,(0,(19,7)),(.63,(19,6)))
  sequence(19,9,(0,(19,9)),(.69,(19,8)))
  sequence(19,11,(0,(19,10)),(.43,(19,11)),(.82,(19,12)))
  sequence(19,14,(0,(19,14)),(.61,(19,15)))
  sequence(19,15,(0,(19,13)),(.47,(19,15)))
  sequence(21,3,(0,(21,3)),(.42,(21,3,1)),(.65,'buy'))
  sequence(21,4,(0,'takeout'),(.33,'belt'),(.66,(21,4)))
  desc(21,4,'出铺','柜上留着钱串，刀已佩在逍遥左腰。肉案的吆喝声在门外响起。')
  desc(21,3,'钱留在柜上','两串铜钱放在柜上。看清刀尖和铜护手，逍遥拿走入鞘的长身佩刀。')
  if (w/'spoken.json').exists():
   changes=read(w/'spoken.json')
   for cue in q['cues']:
    if cue['chapter']+'_'+cue['shot']in changes:cue.update(changes[cue['chapter']+'_'+cue['shot']])
   if 's19_st2'in changes:
    desc(19,2,'认出名号','逍遥在门口停住，试探着问起眼前的老捕快。')
    desc(19,3,'听说三人落网','逍遥提起当年的旧事，老人朝自己比了比。')
    desc(19,4,'御赐封号','少年追问皇上赐名的传说。')
  for x in q['cues']:
   if (x['chapter'],x['shot'])in [('s19','st2'),('s19','st3'),('s19','st4'),('s20','st5')]and x['who'] in ('铁臂神鹰','渔翁'):x['who']+='（暂用字幕）'
 if k==4:
  sequence(23,3,(0,(23,3)),(.65,(23,1)))
  sequence(24,2,(0,(24,2)),(.68,(24,1)))
  sequence(24,6,(0,(24,6)),(.34,'overhear'))
  desc(24,6,'门外有人','“我上仙灵岛去”传出半开的门。黑衣客在廊边收住脚。逍遥只顾托付小虎。')
  sequence(25,4,(0,(25,4)),(.44,'withdraw'))
  desc(25,4,'下楼等他','青衣客试探着问话，首领给两人使眼色，随即向梯口走去。')
  sequence(26,6,(0,(26,3)),(.48,(26,6)))
  sequence(27,1,(0,(27,1)),(.73,(27,3)))
  sequence(27,9,(0,'packup'),(.55,(27,9)))
  desc(27,9,'装入行囊','锤头从包袱里露出来。再抬眼，黑衣客的视线还跟着包袱。')
 if k==5:
  sequence(30,1,(0,(30,1)),(.68,(30,6)))
  sequence(31,2,(0,'boat'))
  sequence(31,3,(0,'boat'),(.46,(31,3)))
  sequence(31,4,(0,(31,5)))
  desc(31,4,'谢了','道谢的尾音落到人已转身的背影上。')
  sequence(33,1,(0,'enemies'),(.65,(33,1)))
  sequence(33,2,(0,(33,2)),(.68,(33,2,1)))
  sequence(34,2,(0,'sole'))
  sequence(35,2,(0,(35,2)),(.36,'second'))
  sequence(36,4,(0,'fifth'),(.59,(36,4)))
  for n,j,u,what in [(34,4,'一','锤头击中石像侧腰'),(35,2,'二','水道尽头腾起白尘'),(35,4,'三','石像的肩头崩落'),(36,3,'四','莲台后方的石座碎裂'),(36,4,'五','锤头震开胸前石纹，落进石屑'),(37,2,'六','最后一击震裂了锤头')]:
   i=by[n,j];text='第'+u+'尊 · '+what;desc(n,j,'第'+u+'尊',what+'。')
   q['cues'].append(dict(t=i['t'],end=i['end'],who='破阵',text=text,chapter=i['chapter'],shot=i['shot']))
  desc(33,1,'合围','大妖堵住正面，两只小妖从路两边逼近，树根挡住退路。')
  desc(37,3,'断在旧裂纹上','第六击之后，铜箍旁的裂纹贯穿锤头，锤柄与锤头脱开。')
  sequence(37,4,(0,(37,4,1)),(.64,(37,4)))
  desc(37,4,'看着水退','逍遥没有再举锤。水花退后，脚下竟露出石路。')
 for (n,j),row in by.items():
  sh=bk['scenes'][n-1]['shots'][j-1];assert sh['id']==row['shot']
  links(n,j,sh,row)
  row['image']=row['frames'][0]['image']
  row['subtitle']='　'.join(x['who']+'：'+x['text'] for x in q['cues']if x['chapter']==row['chapter']and x['shot']==row['shot'])
  row['note']=row['detail']+'｜画面只供审片，定妆、陈设和道具见候选参考。'
 q['notes']=[dict(title='本集审看',items=['故事板用于看表演与剪辑。模型参考显示同一位置的候选素材，尚未提交拍摄。',{3:'从码头到河口，留意南盗侠的名字和刚买的佩刀。',4:'从床前回答到门外的试探，留意谁听到了逍遥和小虎的话。',5:'林战换乐后，先看两次气疗与红果，再看六次破阵与断锤。'}[k]])]
 if any('字幕'in c['who']for c in q['cues']):q['notes'][0]['items'].append('标有“暂用字幕”的对白沿用乐声，尚无可用人声。')
 for sid in sid6(k):
  o=target(k,sid);(o/'_internal').mkdir(exist_ok=True,parents=True)
  if sid==main6(k):sub=copy.deepcopy(q)
  else:
   n=int(sid[1:]);sub=section(q,n,n);sub.update(title=page(source6(sid))['title'].split(' · X48')[0],tagline=bk['scenes'][n-1]['question'])
  sub.update(audio=rel(o/'_internal/mix.m4a'),version=o.name,downloads=[dict(label='下载双版预览'+('与字幕'if sub['cues']else''),file='review.zip')])
  save(json6(k,sid),sub)
 print('ready',k,len(q['items']),len(ordered(q)),len(q['cues']),flush=True)
def critic(k):
 w=dat(k);q=read(json6(k));h=sha(json6(k))[:10];imgs=panel(ordered(q),w/('rev'+h+'_'),246,138,5,30)
 s='\n'.join(i['chapter']+i['shot']+' '+i['title']+' '+i['subtitle']for i in q['items'])
 note={3:'上集受婶婶之托买虾没买到，河口问渔民。着重看听到李三思的往事后逍遥为何失神，走出兵器铺前后钱和佩刀的去向。本集不涉及姓名词源。',4:'上一集主角刚在镇上买了一把刀。看病倒、求药和听墙角这几场是否接得上。',5:'上集主角已拿到破天锤，吞了药，要为婶婶求药。看船、道具、两次林战、六次破阵、断锤和开路。'}[k]
 brief='你是唯一独立观众，仅审第%d集图文静帧。按格子下编号，左到右顺看。'%k+note+'本轮是分镜预览，有台词处附对白，标注仅字幕的地方暂时只有音乐，意在保留原词。判断故事是否易懂，人物空间与道具前后是否有确证错误。仅看得到的内容，不推断没拍的细节，不声称听过声音，不用工具，不访问目录。请以通过或不通过开头，写必改项与依据，限250字。\n'+s
 tag='horizon_story_%d_'%k+h;ask(tag,brief,imgs)
 r=read(work/(tag+'.json'));assert sha(root/r['evidence'])==r['source']
 for p,x in read(root/r['evidence'])['refs'].items():assert sha(root/p)==x
 save(w/'review.json',dict(sheet=sha(json6(k)),report=r))
if __name__=='__main__':
 for k in map(int,sys.argv[1:]):build(k);critic(k)
