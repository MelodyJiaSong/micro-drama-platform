from airmedia import *
from collections import Counter
sys.path.insert(0,str(R))
from tools import shot_pack as sp,scene_board
def sc(d,k):return next(s for s in d['content']['scenes'] if s['id']=='s%d'%k)
FI=E/'filming.json';PR=E/'prompts.json';SB=E/'storyboard/storyboard.json'
work=W/'compile';work.mkdir(exist_ok=True)
stories={(32,1):'青年向右探路。前五秒飘叶逆风时才慢下来，视线从叶落在树根暗处。5.5秒右手拔出左腰的长刀，认出膝高黄绿叶妖，呼吸一顿。8.8秒小妖蹬地扑面，青年本能斜架，撞击后鞋跟刮地，后撤。给他两次急喘的工夫，侧步借树根掩护，等第二扑。13.3秒斜劈将叶妖击散，听见右侧还有响声，转头。格挡和反击实速，停顿留在警觉和反应，心中独白不动口。青年还没学剑法，不挥出任何法术。',
(33,1):'深青大叶妖挡路，青年画左，右手持刀，妖在右。头两秒先让他看清对手。约2至5秒，叶妖触须内旋聚风，脚边水珠和碎叶由缓到急升起，青白螺旋气流逐层显形，树冠先颤，枝叶再被卷进旋风。先见风眼在妖身前收紧，再见风柱边缘掀开泥水。5至7秒风柱由右向左逼近，青年抬刀时衣带与散发先被掀起，硬顶失守，重心后移。风越过他后向左碎散，露出双藤。8至11秒稳住呼吸、盯住藤梢等蓄势，保留观察时间。12秒架开右藤，13秒蹲身避左藤，15秒趁绷紧的一瞬踏前削断。17秒俯身让过反扫，19秒反斩。叶妖失衡落地，他才收刀赶往水岸。旋风只来自大妖，青年用普通长刀格挡和近砍。全速交手，冲击有回弹，心声不动口。',
(38,2):'桃花泉空镜。沿花枝望见左侧青苔树桩和右侧泉池。靛蓝白花外衫叠在岸边，白花簪放在旁边。水波打散桃花倒影。切木瓢舀起清水和一瓣桃花，瓢边水线断开，画幅上缘的几缕黑发滴水。只有物件、发梢与水，不出现人物。',
(38,3):'先拍成年女子低头净发，屏幕右侧，仅拍她安静的侧脸与湿润鬓发，下缘止于下巴。几滴水从发梢落下。石子一响，她先睁眼，再望向左侧，听见第二声脚步。切反打，画左青年慌忙背过身，想抬手问路又止住。树桩在他左前方，泉水在他背后。风吹起外衫滑向浅沟，他抢先接住，白花簪没动，他赶紧把衣物放回。始终背向水面。'}
notes={32:'探步循声。|湿叶贴着地面逆风滑行，停一拍观察。|右手拔出左腰长刀。|黄绿小叶妖抬头，收腿蓄力。|叶妖跃起，青年抬刀拦挡。|他受力回撤，低头喘一口气。|从树根侧方换到外侧。|迎着第二扑仓促斜劈。|叶妖散开，他听到右侧还有动静。',33:'一只深青大叶妖挡路。|触须向内拧，湿叶在它脚边卷起。|风柱从妖物身前逐层收紧，枝叶被吸进风眼。|气流携泥水从右压向左。|刀背被撞偏，衣摆向后掀开。|退步卸力，旋风从他身侧散开。|看清右藤卷起，等它绷直。|刀侧磕开藤尖。|蹲闪另一根藤。|向前换步。|削断受力右藤。|左藤回卷。|俯身擦过。|换脚贴近。|反斩断藤，大妖倒地。|确认背后安全。|听见水声，奔向水岸。'}
def configure():
 sceneSpecs={32:[(1,9,16)],33:[(1,17,23)],38:[(1,5,18),(6,10,15),(11,16,17)]}
 f=rd(FI);p=rd(PR)
 for file in [FI,PR,SB]:
  if not (work/file.name).exists():shutil.copy2(file,work/file.name)
 hashes={f0:sha(f0) for f0 in [FI,PR]}
 newkeys=[]
 for k,parts in sceneSpecs.items():
  fs=sc(f,k);ps=sc(p,k)
  if k==38 and len(fs['shots'])==16:continue
  if k==33 and len(fs['shots'])==17:continue
  preview=[h for h in rd(ash/'preview.json')['items']if h['chapter']=='s%d'%k] if k<38 else [h['entry']for h in rd(W/'board_edit.json')if h['entry']['chapter']=='s38']
  if k==38:assert len(preview)==16
  old=copy.deepcopy(fs['shots']);orig=copy.deepcopy(ps['shots']);fs['shots']=[];ps['shots']=[]
  fs['groups']=[]
  for g,(a,b,d)in enumerate(parts,1):
   fs['groups'].append(dict(id='g%d'%g,shots=['st%d'%i for i in range(a,b+1)]))
   src=ps['groups'][g-1]
   src['shots']=[f'ep1_s{k}_st{i}'for i in range(a,b+1)]
   if (k,g) not in stories:
    fs['shots']+=old[a-1:b];ps['shots']+=orig[a-1:b];continue
   story=stories[k,g];src['duration']=d;lines=src['text'].splitlines();lines[1]=f'时长：{d}秒'
   assert '不说话' in lines[-2],lines[-2]
   lines[-3]=story;src['text']='\n'.join(lines);newkeys.append(src['id'])
   for i in range(a,b+1):
    x=preview[i-1];sample=copy.deepcopy(old[min(i-1,len(old)-1)])
    note=notes[k].split('|')[i-1] if k!=38 else x['detail']
    camera='侧向全景让出风柱路径，跟随衣摆受力转到近景' if k==33 and 2<=i<=6 else '实速侧跟，接触前后切换景别' if k<38 else '物件与涟漪近景'if i<=10 else '单人脸部特写'if i<=13 else '反打背身中近景'
    sample.update(id='st%d'%i,point=x['title'].split(' · ',2)[-1],action=note,beats=note,camera=camera,duration=round(x['end']-x['t'],6),dialogue=[],blocking=story,cast=(['c1','c72']if k==32 else ['c1','c73']if k==33 else [] if i<=10 else ['c34'] if i<14 else ['c1']))
    fs['shots'].append(sample)
    sh=copy.deepcopy(src);sh['id']=f'ep1_s{k}_st{i}';del sh['duration'];del sh['shots']
    nl=lines[:];nl[0]=sh['id'];nl[1]='时长：%d秒'%max(4,math.ceil(sample['duration']+.4));nl[-3]=camera+'。'+note
    sh['text']='\n'.join(nl);ps['shots'].append(sh);newkeys.append(sh['id'])
   assert d>=sum(z['duration'] for z in fs['shots'][a-1:b])-.001
  ps['source']=sp.scene_revision(fs,f['source_revision'])
 for dest,d in [(PR,p),(FI,f)]:
  tmp=dest.with_suffix('.breezetmp');wr(tmp,d);assert sha(dest)==hashes[dest];tmp.replace(dest)
 wr(work/'modified.json',newkeys)
 print('updated',len(newkeys),flush=True)
def storyboard():
 b=rd(SB);digest=sha(SB);f=rd(FI);p=rd(PR);lookup={}
 for a in [ash,meet]:
  for x in rd(a/'preview.json')['items']:lookup.setdefault(x['chapter'],[]).append(x)
 for k in [32,33,38,39,40,41,42,43]:
  sid='s%d'%k;fs=sc(f,k);ps=sc(p,k)
  s=next(z for z in b['scenes'] if z['id']==sid);prev=s['shots']
  shots=lookup[sid];assert len(shots)==len(fs['shots'])==len(ps['shots']),sid
  s['shots']=[]
  for ix,(item,h) in enumerate(zip(shots,fs['shots'])):
   key='ep1_'+sid+'_'+h['id'];d=copy.deepcopy(h);file=R/item['image']
   link=lit if k<34 else game if k<=40 else whole
   d.update(point=item['title'].split(' · ',2)[-1],key=key,shotDir=rel(E/'scenes'/sid/'shots'/h['id']),sourceLinks=[dict(label='游戏实机'if k<=40 else'整集预览',url=url(link))],packPrompt='',inserts=[],adaptation=item['detail'],handleDuration=max(4,math.ceil(item['end']-item['t']+.4)),image=dict(path=item['image'],mtime=int(file.stat().st_mtime*1000)),reviewOnly=True)
   d['duration']=round(item['end']-item['t'],6)
   if item.get('subtitle','').startswith('（心声）'):d['adaptation']+=' '+item['subtitle']
   if k==43 and ix==7:d['inserts']=[dict(path=rel(Z/'view.png'),at=47/24,label='海门与远帆 · 仅供审看')]
   s['shots'].append(d)
  s.update(purpose=fs['purpose'],time=fs['time'],location=fs['location'],total=round(sum(x['duration']for x in s['shots']),5))
  if k in [32,33,38,39]:
   s['question']={32:'落叶为什么逆着风走？',33:'他连剑法都没学过，怎么躲过风咒与双藤？',38:'听见水声，逍遥在岸上看到了什么？',39:'她愿意把药给一个陌生人吗？'}[k]
  for g in fs['groups']:
   fs0=[s['shots'][int(id[2:])-1]['image']['path']for id in g['shots']]
   nx,ny=scene_board.grid(len(fs0));file=E/'scenes'/sid/'groups'/g['id']/'board.png'
   if file.exists()and not(work/sid/file.parent.name/'board.png').exists():
    d0=work/sid/file.parent.name;d0.mkdir(exist_ok=True,parents=True);shutil.copy2(file,d0/file.name)
   args=sum([['-i',path] for path in fs0],[])
   graph=';'.join(f'[{i}:v]scale=512:288,setsar=1,format=rgb24[x{i}]'for i in range(len(fs0)))
   graph+=';'+''.join(f'[x{i}]'for i in range(len(fs0)))+'xstack=inputs='+str(len(fs0))+':fill=black:layout='+'|'.join(f'{i%nx*512}_{i//nx*288}'for i in range(len(fs0)))+f',pad={nx*512}:{ny*288}:0:0[v]'
   run([*args,'-filter_complex',graph,'-map','[v]','-frames:v',1,'-threads',1,file],R)
 import re
 b['notes']=[re.sub(r'47 场 · [0-9]+ 镜',f"47 场 · {sum(len(n['shots'])for n in b['scenes'])} 镜",ln)for ln in b.get('notes',[])]
 b['links']=[dict(label='第三集 · 风咒与初遇',href=url(whole)),dict(label='桃花泉实机',href=url(game)),dict(label='林战实机',href=url(lit))]+[l for l in b.get('links',[]) if l['href']not in (url(whole),url(game),url(lit))]
 temp=SB.with_suffix('.next');temp.write_text(json.dumps(b,ensure_ascii=False,separators=(",",":")),"utf8");assert rd(temp)==b and sha(SB)==digest;temp.replace(SB)
 print('storyboards',sum(map(len,lookup.values())))
if __name__=='__main__':
 if 'boards'in sys.argv:storyboard()
 else:configure()
