from finals6 import *
from submit6 import pr
from collections import defaultdict
q7=read(out('s7-s16')/'audio_preview.json')
map7={7:[3,9],8:[4,6,9,10],9:[3,7,11],10:[6],11:[5,7],12:[6],13:[7],14:[7],15:[5],16:[5,9]}
space={7:'清晨灶间，逍遥在画左望右，老板娘在画右望左。灶后有两口锅，买虾的一串钱放在案边。交钱后钱已收进内襟。',8:'井台边，洗衣的来福婶在左，提水的旺财嫂在右。逍遥靠路边。两女人说街坊事看对方。',9:'逍遥沿巷子往田埂走，同伴在他停步后才开口。',10:'丁伯在右边田埂，逍遥在左，锄头落地支稳。逍遥低头应声再看向丁伯。',11:'双辫秀兰在画左，逍遥在右，两人隔着短短一步，脚边水桶始终落地。',12:'药铺门在左，药柜在右。逍遥站入口，白发老人坐在靠右的小凳。大夫在柜台后看进门青年。',13:'深蓝衣香兰在画左看右边青年，青年看左，双辫的妹妹留在远处木门旁。',14:'沿岸鱼棚。逍遥在画右、鱼嫂在左，一只空竹篓，案上只有两尾鱼。',15:'肉案后张大叔在右，逍遥在左，隔着案角跟他说话。',16:'左边是巷子和逍遥，摊主在右边。买果妇人站在外面，灰头帕老人站在果摊里，隔壁卖菜的老杨是中年妇人。'}
def cuts(n,j):
 return {(7,1):'她说完，把桌边一串五十文向他推近，他用空着的右手接过收进怀里。给买虾的钱始终单独收。',(7,2):'她先与他对视，后望回锅里。青年收好铜钱，出门前仍有店巾，过门槛后径直走向井台。',(8,1):'先让观众俯瞰水镇三秒，切井台。来福婶看新来的逍遥再开口，青年停步回看她。',(8,2):'两个女人面对面聊，声音压低，逍遥只在路边听。',(8,3):'先从旺财嫂说书似的神情起，切向来福婶，再切逍遥若有所思的回望。',(8,4):'灶烟后篱笆里，阿珠只朝鸡群轻声唤。',(9,1):'深蓝衣香兰在画左，逍遥在右。她看他一眼，羞得说不出来。',(9,2):'王小虎站画右仰头，逍遥在画左俯身。小虎是刚立了大功的孩子，现在只想玩。',(9,3):'两端各一个孩子摇长绳，红衣孩子中间跳。绿衣小弟唱童谣，逍遥隔着绳弧装凶，红衣孩子答他。',(11,2):'礼物暂不出现，不递出去，逍遥空手离开。',(12,1):'旺财嫂是他脑海里的声音，只在药柜镜头响起，屋内三人都不对嘴。',(14,1):'前四秒只看岸上人流和渔船。婶婶的声音来自回忆，不出现在河边，没有人拿走鱼。',(16,1):'买果时他从腰侧另摸出自己的几枚散钱，买虾的整串钱仍在怀里。只将一枚红果收进布袋。',(16,2):'从菜摊接上，老杨看着逍遥讲小虎。最后停在青年目光的变化，他望着码头，不是对着镜头喊话。'}.get((n,j),'')
def spec(n,j,rows,solo=False):
 g='ep1_s%d_'%n+(rows[0]['shot']if solo else 'g%d'%j)
 bucket={};scope=readreg
 for i in rows:
  for r in i['referencePacks'][0]['images']:
   path=r['path'];name=r['name'];role=r['role']
   if path in bucket or role=='市集远景群演':continue
   if path in scope['assets']:key,role=scope['assets'][path]['bindings'][0]
   else:
    word=next(part for part in Path(path).parts if re.match('^(bg|c|p)[0-9]+_',part))
    key=word if role!='人物定妆'else word.split('_')[0]+'_'+name
    role={'场景':'场景净景','道具':'道具定型','人物定妆':name+'三视图'}[role]
   bucket[path]=dict(key=key,role=role,kind='image',path=path)
 lines=[];action=[];t=rows[0]['t']
 for i in rows:
  lx=[v for v in q7['cues']if v['chapter']==i['chapter']and v['shot']==i['shot']]
  action.append(i['detail'].replace('画左边','画左').replace('婶婶已','老板娘已'))
  for x in lx:
   actor=x['who'].split('（')[0];c=names[actor];cid=c['id']
   src=pr['voice_samples'][cid[1:]]['path']if cid in ('c1','c2')else c['screenTestAudio']
   assert (root/src).exists()
   bucket[src]=dict(key=cid+'_'+actor+'_audio',role=actor+'的声音',kind='audio',path=src)
   lines.append(x['who']+'：'+x['text'])
 refs=list(bucket.values());sec0=max(4,math.ceil(rows[-1]['end']-t+.48));assert sec0<=30
 tag='、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs)
 same='逍遥的五官按选角近照，身形与米麻短衫看三视图。'if 'c1B_'in tag else ''
 if 'p5_'in tag:same+='米白店巾搭他右肩。'
 if n==7 and j==2:same+='过门前他顺手收起店巾。'
 voice='声音：人物依次用各自声样的嗓音自然说普通话，表情和嘴型随对白。对方安静听完再回话。只说一次下列每句。'if lines else '全段无人说话，只留同期环境声。'
 text='\n'.join([g,'时长：%d秒'%sec0,'比例：16:9','参考：'+tag,'实景真人电影，江南水镇清晨，薄雾散开，低饱和旧木色，逆光和肤色自然。人物图片只确定长相与衣服，神态动作自由。'+same,'空间与连续性：'+space[n],'表演：'+''.join(action)+(cuts(n,j)if not solo else ''),'说话先看对方眼睛。双人侧面交代位置，再切反应和近景，对手始终在原来的方向。镜头只看他们，不让人物看观众。'if len(lines)>1 else '让视线和呼吸先于动作，镜头不抢戏。',voice,*lines,'保持自然动作声，无配乐、字幕、文字或水印。'])
 job=dict(id=g,text=text,refs=refs)
 if not solo:job.update(duration=sec0,shots=['ep1_s%d_'%n+i['shot'] for i in rows])
 assert not shot_pack.model_problems(job,'seedance2.5')
 return job
readreg=read(reg)
def prepare2():
 getmodel(w7)
 for f in [pp,bp,reg,ep/'filming.json',drama/'production_checklist.json',drama/'production_checklist.md']:back6(w7,f)
 fi=read(ep/'filming.json');prom=read(pp);data=prom['content']['scenes']
 assert all(int(s['id'][1:])<=6 for s in data) or (w7/'keys.json').exists()
 data[:]=[s for s in data if int(s['id'][1:])<=6]
 keys=[];shots=[];rev=copy.deepcopy(readreg);pins={};mappings={};allrows=[]
 for n,bounds in map7.items():
  sid='s%d'%n;sc=fi['content']['scenes'][n-1];assert sc['id']==sid
  slices=[i for i in q7['items']if i['chapter']==sid]
  assert len(slices)==len(sc['shots'])==bounds[-1]
  gs=[];sc['groups']=[];ss=[];off=0
  for j,last in enumerate(bounds,1):
   rows=slices[off:last];off=last
   g=spec(n,j,rows);gs.append(g);keys.append(g['id'])
   sc['groups'].append(dict(id='g%d'%j,shots=[i['shot']for i in rows]))
   mappings[g['id']]=dict(start=rows[0]['t'],end=rows[-1]['end'],shots=[x['shot']for x in rows],seconds=g['duration'])
   for row in rows:
    st=sc['shots'][int(row['shot'][2:])-1];assert st['id']==row['shot']
    st.update(action=row['detail'],beats=row['detail'],point=row['title'].split(' · ',1)[-1],duration=round(row['end']-row['t'],6),blocking=space[n])
    st['dialogue']=[dict(speaker=x['who'].split('（')[0],text=x['text'],direction='画外回想'if '回想'in x['who']else '看着对方说话')for x in q7['cues']if x['chapter']==sid and x['shot']==row['shot']]
    ss.append(spec(n,j,[row],True));allrows.extend(x['text']for x in st['dialogue'])
  data.append(dict(id=sid,source=shot_pack.scene_revision(sc,fi['source_revision']),groups=gs,shots=ss))
  shots+=gs+ss
 assert allrows==[x['text']for x in q7['cues']]
 for j in shots:
  for r in j['refs']:
   if r['kind']!='image':continue
   path=r['path'];f=root/path;h=finger(f);assert h not in rev['review']
   use={'c':'identity','p':'prop','b':'plate'}[r['key'][0]]
   if path not in rev['assets']:
    z=w7/'samples'/h;z.mkdir(exist_ok=True,parents=True);(z/'upload').mkdir(exist_ok=True)
    origp=z/f.name
    if not origp.exists():shutil.copy2(f,origp)
    dst=z/shot_pack.upload_copy(z,dict(kind='image',file=f.name,tag='@图片1'));assert sha(dst)not in rev['review']
    rev['assets'][path]=dict(sha256=h,upload=sha(dst),use=use,bindings=[[r['key'],r['role']]])
    rev['allowed'].setdefault(h,[])
    if use not in rev['allowed'][h]:rev['allowed'][h].append(use)
   t=rev['assets'][path];assert t['sha256']==h and [r['key'],r['role']]in t['bindings']
   pins[path]=h
 print('mapped',len(shots),len(pins),len(keys),sum(i['seconds']for i in mappings.values()),flush=True)
 save(w7/'timeline.json',mappings);save(w7/'keys.json',keys)
 for f,z in [(reg,rev),(ep/'filming.json',fi),(pp,prom)]:
  assert sha(f)==sha(back6(w7,f))or read(f)==z,f
  if read(f)!=z:save(f,z)
 assert not shot_pack.run(ep,None,True,False)
 assert not shot_pack.run(ep,None,False,True)
 print('synced',stamp(),flush=True);cold(w7)
if __name__=='__main__':prepare2()
