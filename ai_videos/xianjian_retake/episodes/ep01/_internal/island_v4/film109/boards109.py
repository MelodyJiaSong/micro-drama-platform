from pages109 import *
from copy import deepcopy
from tools import shot_pack
from functools import lru_cache
source=read(E/'prompts.json')['content']['scenes']
scs=[(s['id'],g)for s in source if s['id']in [f's{i}' for i in range(34,44)] for g in s['groups'] if g['id'] not in ['ep1_s34_g5','ep1_s34_g6']]
assert [k for _,g in scs for k in g['shots']]==['ep1_'+z['shot']for z in old]
ao=A/'board.m4a';meters=read(A/'levels.json')
assert sha(ao)==meters['sha'] and meters['meters']['peak']<-.5
mark=hashlib.sha256((meters['sha']+''.join(sha(A/f'p{i:03}.jpg')for i in range(1,183))+sha(__file__)).encode()).hexdigest()[:12]
home=out/'_internal'/mark
home.mkdir(parents=True,exist_ok=True)
def copy(p,dest):
 dest.parent.mkdir(exist_ok=True,parents=True)
 if not dest.exists() or sha(dest)!=sha(p):shutil.copyfile(p,dest)
 return rel(dest)
def link(title,path):
 p=E/'previews'/path;assert (p/'preview.json').exists()
 return dict(label=title,href='/episode-preview?path='+rel(p))
first=[('确认安全','大妖伏地。逍遥弓着背喘息，先看倒下的藤蔓，再扫一眼树根和路中间。三处都没动静。'),('收刀出林','刀收回左腰。他循着前面的水声跑出林间空地，右胯的灰麻包还在。'),('湿石小路','人从画外经过，镜头留在空荡荡的小路上。湿亮的石缝向深处拐去，树后还看不到水。'),('脚步渐慢','低机位跟着脚步跨过泥水，前面亮起来。他听清了水声，慢下脚步。')]
first+=[(x['title'].split(' · ')[-1],x['detail']) for x in bridge['items'][54:58]]
names={9:'石堤在脚下断了，前面只剩水。逍遥的视线顺着浮叶移向远处。',10:'从肩后抬高，水道被高低错落的白柱隔开。远处只有雾，眼前看不出哪一条能走通。',12:'脚底的叶面往水里沉了一点，又将他稳稳托起。',19:'第一尊倒了。逍遥没停下来庆贺，扭头找下一座石台。',26:'他拿起莲蓬里那颗雪白的莲子，舍不得吃。',27:'看一眼莲子，仔细收进包里，想带回去给婶婶。',30:'他的手伸出去，停在一个空的莲蓬前。',31:'刚才明明从这里摘过莲子。他愣了一下，回头去找那截断柱。',35:'他不再急着往前跳，等脚下的荷叶自己靠向白柱。',44:'第二尊倒下，他扶膝喘气，目光还盯着下一个落脚点。',49:'第三尊已碎。碎石沉进水里，切回客栈病榻，婶婶正闭着眼。',56:'白石也像个人影。他举锤到一半，发现手势和前面三尊石武士不同。',57:'沿着白石衣纹看过去，手中是一枝莲花。他想起那句「苦海无涯，回头是岸」。',58:'认出是观音，他止住了锤。白石毫发无损。',59:'锤子缓缓落下，他顺着观音的视线转头。',60:'望向来时的水路。他一时以为是让自己放弃求药。',61:'摊开手，掌心里还留着要带给婶婶的那颗莲子。',64:'他抬起眼。再走一次，这回要记住怎么回来。',80:'第五尊已倒。锤柄裂开，他试着握紧，确认还能不能再撑一下。',83:'掀开荷叶边缘，露出压着的黄纸。',90:'锤头击中最后一尊石武士的胸甲，石甲和锤柄同时裂开。',93:'放下断柄，锤头和碎柄都留在第六座石台，之后双手空着。',94:'他等着水面退去。涟漪散尽，什么也没发生。',96:'他在心里重新数过六处落点。没有漏掉，为什么还是没有路？',101:'荷叶打滑，他俯身稳住，在水里看见自己的倒影。',102:'水面的白影让他想起刚刚放下锤子时，观音望着的方向。',104:'他把手收回来，攥住莲子，终于想通了「回头」两字。',105:'他真的转身去看自己走过的路。',106:'顺着两列荷叶之间的水纹，一段石阶正藏在水下。',107:'光线斜过去，水下那一级一级的轮廓变得清楚。',115:'他回到最初的缺口，水位落下，湿漉漉的石路从雾里露出来。',122:'他正低头辨认草药，背后传来一声舀水声，手停了下来。',129:'姑娘低头洗去发梢上的花瓣。镜头只取面部。',130:'她听见脚步，先抬眼，没出声。',132:'他这才弄懂那阵水声，慌忙转身，避开泉边。',133:'视线停在岸上的蓝衫和花簪。这一路难得遇见一个能问路的人。',134:'他背对泉水，把白巾搭回桩边，空出双手。',137:'他背对水面，拱手说出求丹的来意。',144:'再看树桩，蓝衫和花簪都不见了。',146:'他刚回到空树桩前，第一道雷擦着他的脚边落地。',149:'第三道雷封住池边，他只得折回。',150:'身后急促的双闪把退路堵死，他俯身护头。',155:'烟尘散开，灵儿已穿好蓝衫。她从画右追到树桩边，手上还带着电光。',163:'她终于松开指诀，转过身让他跟上。',169:'进门后，逍遥留在池边，灵儿绕到内室去取药。',173:'逍遥双手捧住药瓶，确认握稳，灵儿才松开手。',177:'他把紫金丹收进右胯的包里。这时才认真听清她的名字。',179:'她指着海面。对她来说，看不见的岸那边比眼前的仙境更新鲜。'}
def build():
 cues=read(A/'captions.json')
 items=[];groups=[];checks=[];seenrefs={}
 for j in range(182):
  num=j+1
  if j<8:
   sid='s33';key='st'+str(12+j);title,detail=first[j]
  else:
   i=old[j-8];sid=i['chapter'];key=i['shot'].split('_')[-1];title=i['detail'];detail=names.get(num,title)
  a,b=cuts[j]/24,cuts[j+1]/24
  im=copy(A/f'p{num:03}.jpg',home/f'boards/{num:03}.jpg')
  items.append(dict(t=a,end=b,title=f'{sid.upper()} · {key} · {title}',chapter=sid,shot=key,note=detail,detail=detail,badge=f'{b-a:.2f} 秒',image=im,referenceUse='review-only',subtitle=' '.join(z['text'] for z in cues if a<=z['t']<b)))
 viewhash={sha(x['image'])for x in items}
 def group(label,title,indices,seconds,prefix,suffix,files):
  folder=home/'seedance'/label
  ins=[]
  for v in files:
   i=deepcopy(v);original=Path(v['path'])
   assert original.exists() and v.get('sha256',sha(original))==sha(original),v
   i.update(path=copy(original,folder/'upload'/original.name),bytes=original.stat().st_size,sha256=sha(original))
   assert i['sha256']not in viewhash and i['kind']in ('image','audio')
   if i['kind']=='image':
    with Image.open(original)as im:i.update(width=im.width,height=im.height)
   if i['kind']=='audio':
    i.update(seconds=float(probe(original)['format']['duration']))
   ins.append(i)
  begin=cuts[indices[0]];actual=cuts[indices[-1]+1]-begin
  shots=[]
  for j in indices:
   a=(cuts[j]-begin)*seconds/actual;b=(cuts[j+1]-begin)*seconds/actual
   text=items[j]['detail'].rstrip('。')
   shots.append(dict(item=j+1,text=f'镜头 {j+1}（组内 {a:.2f}–{b:.2f} 秒）{text}。'))
  g=dict(id=label,title=title,seconds=seconds,prefix=prefix,shots=shots,suffix=suffix,inputs=ins)
  txt=joined(g);p=folder/'prompt.txt';p.write_bytes(txt.encode())
  assert set(re.findall(r'@(?:图片|音频|视频)\d+',txt))=={x['tag']for x in ins}
  g.update(promptPath=rel(p),promptSha256=sha(p))
  groups.append(g)
 for k,title in enumerate(['收刀出林','走到堤头']):
  g=bridge['seedance']['groups'][11+k]
  p=g['prefix']
  if not k:
   p=p.replace('剑身长度、剑格','刀身长度、护手').replace('他没学过剑法，只能凭本能挡、闪、砍，','').replace('右手只持','收刀前右手只持')
  group(f'S33-G0{4+k}',title,list(range(k*4,k*4+4)),15 if k==0 else 11,p,g['suffix'],g['inputs'])
 j=8
 for sid,g in scs:
  name=g['id'];grp=name.split('_')[-1];base=E/'scenes'/sid/'groups'/grp/'资料包'
  meta=read(base/'manifest.json');txt=rd(base/'prompt.txt').strip()
  assert hashlib.sha256(g['text'].encode()).hexdigest()==meta['prompt_sha256']==read(T/'ledger'/(name+'.json'))['prompt']
  assert shot_pack.filled(g['text'],g['refs']).strip()==txt
  files=[]
  for r in meta['refs']:
   p=base/r['upload'];nm=r['key'].split('_',1)[-1].replace('_audio',' · 声线')
   if r['key'].startswith('bgI'):nm=r['role']+' · '+nm
   files.append(dict(tag=r['tag'],name=nm,role=r['role'],kind=r['kind'],path=rel(p)))
  lines=txt.splitlines()
  count=len(g['shots'])
  prefix='\n'.join(lines[3:-1])
  prefix=prefix.replace('蓝衫落回树桩，青年松手','蓝衫仍留在原地，青年把白巾搭回树桩后松手')
  group(sid.upper()+'-G'+grp[1:].zfill(2),items[j]['title'].split(' · ')[-1]+'至'+items[j+count-1]['title'].split(' · ')[-1],list(range(j,j+count)),int(lines[1][3:-1]),prefix,lines[-1],files)
  checks.append([name,meta['prompt_sha256'],sha(base/'prompt.txt'),groups[-1]['promptSha256']])
  j+=count
 assert j==182 and len(groups)==31
 assert [sh['item']for g in groups for sh in g['shots']]==list(range(1,183))
 chapters=[dict(id='s33',title='S33 · 战后出林',t=0)]+[dict(id=k['id'],title=k['title'],t=next(x['t']for x in items if x['chapter']==k['id'])) for k in orig['chapters'][3:]]
 audio=copy(ao,home/'story.m4a');h=sha(audio)
 d=dict(version=3,kind='storyboard',part='ep03',title='第 3 集 · 出林以后',lang='zh',tagline='有声故事板 · 出林、六像破阵、桃花泉初遇、水月宫求药 · 拟拍资料待审',duration=length/24,editVersion=mark,audio=audio,sha256=h,items=items,cues=cues,chapters=chapters,
 navigation=[link('接前段 · 林战正片','ep03_grove_final109'),link('实机 · 六像走法','ep04_lotus_path'),link('实机 · 莲池和水月宫','game_arc_80'),link('实机 · 泉边和追雷','ep03_spring_game')],
 notes=[dict(title='本次审看',items=['静帧选自本剧已有分镜和片源。审看图只用于阅读剧情，拟上传的原件可在「Seedance 镜头与参考」逐个打开。','对白、回忆、环境声与配乐随时间轴播放。'+('含十句新配心声。'if len(cues)>33 else '迷宫里用画面和三段回忆交代心思。另拟的十句独白还未收到录音，没有放入台词或字幕。'),'出林以后只预览故事板。本轮未提交任何战后镜头。'])],
 seedance=dict(model=bridge['seedance']['model'],format='16:9 · 720p',cutSha256=h,groups=groups))
 save(home/'provenance.json',dict(stills=read(A/'stills.json'),audio=meters,groups=checks,reviewOnly=True))
 save(out/'audio_preview.json',d)
 print(mark,len(items),len(cues),len(groups),sum(len(g['inputs'])for g in groups),len(viewhash),length/24)
if __name__=='__main__':build()
