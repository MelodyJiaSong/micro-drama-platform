from story110 import *
from collections import Counter
from functools import lru_cache
import math
us=read(L/'sound.json')
assert sha(L/'maze.m4a')==us['sha']
inputs={v['name']:v for g in old['seedance']['groups'][:20]for v in g['inputs']}
newrefs={'砖':('hub','八角台 · 未启动','四块灰砖齐平，四周没有桥'),'褐':('leaf','铜褐荷叶 · 渡叶','绿叶相连可走，铜褐厚叶单独载人'),'像':('idol','石武士 · 同一尺寸','六尊同模同高，脚底至发髻约3.25米，不计基台'),'桥':('bridge','八角台 · 升桥后','只在六尊已破且脚踩砖心之后出现')}
codes={'青':'李逍遥','脸':'选角近照','包':'灰麻行囊','刀':'长身佩刀','锤':'破天锤','断':'断裂的破天锤','观':'场景净景 · guanyin','婶':'李大娘病中','榻':'场景净景 · sick2','莲':'雪莲子','符':'五灵符','桃':'场景净景 · peach1','草':'止血草','声':'李逍遥 · 声线','堤':'堤头浮叶'}
for k,(n,title,role)in newrefs.items():
 p=X/(n+'.png');dst=X/(n+'_upload.jpg')
 if not dst.exists():sp.run(['ffmpeg','-y','-v','error','-i',p,'-vf','scale=1280:-2','-q:v','2',dst],check=True)
 with Image.open(dst)as im:inputs[title]=dict(name=title,path=rel(dst),role=role,kind='image',sha256=sha(dst),width=im.width,height=im.height,bytes=dst.stat().st_size)
 codes[k]=title
def cp(p,q):
 q.parent.mkdir(exist_ok=True,parents=True)
 if not q.exists() or sha(q)!=sha(p):shutil.copyfile(p,q)
 return rel(q)
# Explicit continuity constraints for each generation group. Keys are source ids.
units=[
 (4,'收刀出林','*',''),(8,'林尽见水','*',''),
 (13,'绿叶托住脚','堤褐','初见莲池，视野被白柱、雾和水道分割。只试脚下绿叶，水路尚未解开。'),
 (-5,'先踩到灰砖','砖褐','八角台上没有雕像。初次过台，四块灰砖和十字缝全暗，沉水石路没有任何反应。'),
 (-12,'脚未动，叶自渡','褐','直到双脚上叶，铜褐叶才载人离开。跟住手足的惯性，水线、尾波、转弯、减速和停靠连续呈现。'),
 (19,'第一尊 · 第一次落锤','像锤','第一尊在窄堤尽头。先交代人像同框，再切局部，膝甲受击后裂纹上行至胸口。回忆男声在后期叠入。'),
 (24,'裂柱旁的岔口','褐','锤子挂回身后。白石柱上的裂口嵌一小片粉花瓣，随后回到这个位置时，花瓣仍卡在那里。'),
 (31,'回到空莲蓬','褐莲','只有一颗白色莲子，收好就不再长出来。空莲蓬后始终是同一根裂柱，切回相同机位。'),
 (37,'他开始等落点','褐像','先看叶子在哪一头停下再决定换乘。右胯袋里的莲子不再露出。'),
 (43,'第二尊 · 改换水路','褐像锤','顺着叶尖的方向接近第二尊，靠岸才看清全貌。第一尊永不复现。'),
 (48,'第三尊 · 借力敲裂','像锤','第三尊前露出半岛边沿。腰甲先碎，护臂才落到水里。'),
 (49,'隔水想到病榻','婶榻','仅一位病中妇人闭眼躺在客栈床上，枕头、被褥和木床清楚。这是主观回忆。'),
 (54,'雾里有白影','观锤','半途歇脚，镜头由湿润眼睛移到水雾里的白色衣纹。先不揭示面貌。'),
 (60,'认出观音','观锤','观音是白玉立像，绝不击打。台座刻「苦海无涯 回头是岸」八字，字样为道具上的实物刻字。'),
 (64,'想起许过的诺','婶榻莲','一颗莲子从包中取出又收回，夹一镜客栈病榻的回忆，回忆声由后期加入。'),
 (70,'第四尊 · 宽台近端','褐像锤','第四与第五尊分居同一宽平台的两端，受雾遮挡，本段只看见近端这尊。'),
 (78,'第五尊 · 宽台远端','像锤','第四尊已碎，走到同一平台另一端。砸在第五尊膝甲的瞬间，锤柄刚刚裂开，尚未断。'),
 (86,'最后一次还能用吗','锤符褐像','锤柄已有裂纹，锤头仍连接。五张符取走后全部收入同一只灰布包，没有施法。'),
 (90,'第六尊 · 最后一锤','褐像锤','仅有最后一尊，窄堤外是深水。破天锤柄有裂纹，最后一次命中才从裂口折断。'),
 (95,'断锤留下，路没来','断','只见最后一尊倒下的碎石和断锤。断柄放回台上就留在原地，不许重新挂在身上。远处水面依旧空。'),
 (101,'六处都找过了','褐','双手空着，锤已经不在身边。石武士全无，桥尚未出现。'),
 (106,'回头是岸','观砖莲','观音仍完好。先是水中倒影、回想刻字，最后想起最初踩过的暗砖。回忆中方砖不亮。'),
 (112,'循裂柱回到八角台','褐砖','顺原航道找到缺口石柱，重见最初那座八角台。六尊都已敲碎，十字缝只透一线微光；停在台外圈，水仍空。'),
 (118,'脚落砖心，白柱成路','砖桥','从同一台面、同一视向做前后变化。脚压下中心后才出现金光和水响，再由近到远升起单列八角白柱，顶面齐平接成路。没有预先露出的阶梯。'),
 (123,'听见水声','桃草声','青年独自上岸。止血草留在原地。环境转为暖色桃林，听见水声，停在他转头看向画外的一刻。全段始终只有一个人。')]
def build():
 seq=parse()
 tag=hashlib.sha256((sha(__file__)+sha(W/'story110.py')+us['sha']+''.join(sha(r['file'])for r in seq)+''.join(inputs[codes[k]]['sha256']for k in codes)).encode()).hexdigest()[:12]
 home=out/'_internal'/tag;home.mkdir(exist_ok=True,parents=True)
 music=cp(L/'maze.m4a',home/'story.m4a')
 chapters=[];items=[];groups=[];cnt=Counter();gs=Counter()
 names=['出林','荷叶渡与空莲蓬','换一条水路','回头是岸','最后一锤与升桥','桃林里']
 for row in seq:
  s=row['sid'];cnt[s]+=1;key='st'+str(cnt[s]+(15 if s=='s33'else 0))
  a,b=row['first']/24,row['last']/24
  if cnt[s]==1:chapters.append(dict(id=s,title=s.upper()+' · '+names[int(s[1:])-33],t=a))
  dest=home/f"images/{len(items)+1:03}.jpg"
  img=cp(row['file'],dest)
  cue=' '.join(u['text']for u in us['voice']if a<=u['t']<b)
  items.append(dict(chapter=s,shot=key,title=f"{s.upper()} · {key} · "+row['title'],image=img,t=a,end=b,detail=row['text'],note=row['text'],badge=f'{b-a:.2f} 秒',referenceUse='review-only',subtitle=cue))
 first=0
 for to,title,ref,stage in units:
  last=next(j for j,z in enumerate(seq)if z['num']==to)
  section=seq[first:last+1];sid=section[0]['sid'];assert all(x['sid']==sid for x in section)
  gs[sid]+=1;gid=f"{sid.upper()}-G{gs[sid]+(5 if sid=='s33' else 0):02}"
  folder=home/'seedance'/gid
  n=items[last]['end']-items[first]['t'];sec=max(4,math.ceil(n-1e-6));assert sec<=30
  if ref=='*':
   before=old['seedance']['groups'][len(groups)]
   files=deepcopy(before['inputs']);prefix=before['prefix'];suffix=before['suffix']
   if last==3:prefix=prefix.replace('也倒在路侧','已枯萎消失，路侧只剩几片落叶')
  else:
   extra='' if to==49 else '青脸包刀'
   ref=extra+ref;files=[deepcopy(inputs[codes[k]])for k in ref]
   seen=Counter();refdesc=[]
   for k,v in zip(ref,files):
    key=v['kind'];seen[key]+=1;v['tag']='@'+('图片' if key=='image' else '音频')+str(seen[key]);refdesc.append(v['tag']+' '+v['name'])
   prefix='横屏古装真人电影，自然比例，水面和皮肤有真实质感，前后朝向连续。'+'，'.join(refdesc)+'。'
   if extra:
    prefix+='青年高马尾、米色短衫与黑护腕，正赶着求药。灰麻小包贴在右后胯，长刀在左腰鞘内。只参考定妆，不照搬表情与姿势。'
   if to==37:prefix+='远处隔水能望见青石武士，身高3.25米。只露远影，隔着柱墙，不能直接抵达。'
   elif '像'in ref and to==86:prefix+='上一座已碎。最后一座石武士只在段末远处露出轮廓，石像通高3.25米。'
   elif '像'in ref:
    prefix+='六座阵眼同一青灰石武士，头顶发髻、两拳垂下，脚底到髻顶3.25米。青年身高1.78米。脚踩同一水平面，不垫高台，平视时青年头顶刚过石像腰带。先远景同框给比例，近景不改大小。此前已碎的武士不再出现。'
   if '褐'in ref:prefix+='绿叶相连，受重起伏仍留在原处。单独的铜褐色厚荷叶会载人沿固定水道往返，白石柱旁才换乘。'
   prefix+='\n'+stage.replace('；','。')
   suffix='只留真实同期环境与动作声，光线和动作在转场处延续。无配乐、字幕、水印。'+('镜头内只有青年念地名「仙灵洞天？」一次，用他自己的音色。'if to==123 else '无台词，不做说话口型。')
  for f in files:
   assert sha(f['path'])==f['sha256']
   f['path']=cp(f['path'],folder/'upload'/((f['kind']+re.search(r'\d+',f['tag'])[0])+Path(f['path']).suffix));f.pop('source',None)
  shots=[]
  for i in range(first,last+1):
   a,b=[(items[i][k]-items[first]['t'])*sec/n for k in ['t','end']]
   shots.append(dict(item=i+1,text=f"镜头 {i+1}（组内 {a:.2f}–{b:.2f} 秒）"+seq[i]['text']))
  g=dict(id=gid,title=title,prefix=prefix,shots=shots,seconds=sec,suffix=suffix,inputs=files)
  pt=folder/'prompt.txt';pt.write_bytes(joined(g).encode())
  g.update(promptPath=rel(pt),promptSha256=sha(pt));groups.append(g)
  first=last+1
 assert first==len(items)
 d=dict(version=3,kind='storyboard',title='第 3 集 · 荷叶渡',tagline='出林至桃林 · 有声故事板 · 只审到听见水声',duration=ends/24,audio=music,part='ep03',lang='zh',editVersion=tag,sha256=us['sha'],chapters=chapters,items=items,cues=us['voice'],seedance=dict(model=old['seedance']['model'],format='16:9 · 720p',cutSha256=us['sha'],groups=groups),
 navigation=[dict(label='实机 · 五尊与六尊踩砖对照',href='/episode-preview?path='+rel(E/'previews/ep03_lotus_game110')),dict(label='上段 · 林战正片',href='/episode-preview?path='+rel(E/'previews/ep03_grove_final110'))],
 notes=[dict(title='这次重走后改了什么',items=['绿叶能走，铜褐叶载人。故事用裂柱和空莲蓬交代走错路，再次遇见裂柱时，他已经能找回起点。','原作敲碎六尊石像后，踩回八角台中心才升起一排白柱。十字缝透光是给观众的提示。六尊统一按约 3.25 米设计。','保留三段回忆和一句现场台词。识路靠动作、声音和视线呈现，画面下方为分镜说明。所有剧照仅供审看，右侧可查拟拍资料。'])])
 refs={sha(i['image'])for i in items}
 assert [q['item']for g in groups for q in g['shots']]==list(range(1,136))
 for g in groups:
  assert set(re.findall(r'@(?:图片|音频|视频)\d+',joined(g)))=={x['tag']for x in g['inputs']}
  assert not any(key in joined(g)for key in ['水下的台阶','水面下的台阶','雷咒','赵灵儿','水月宫','沐浴'])
  assert rd(g['promptPath'])==joined(g)
  for x in g['inputs']:assert x['kind']!='video' and x['sha256'] not in refs and sha(x['path'])==x['sha256']
 assert len([to for to,_,r,_ in units if '像'in r and '锤'in r and '符'not in r])==6
 assert len({i['sha256']for g in groups for i in g['inputs']if i['name'].startswith('石武士')})==1
 save(home/'assembly.json',dict(frames=seq,voice=us,scale=[3.25,1.78],ids=[14,41,46,68,74,88],evidence=sha(E/'previews/ep03_lotus_game110/_internal/evidence.json')))
 save(out/'audio_preview.json',d)
 print(tag,len(items),len(groups),sum(len(g['inputs']) for g in groups),len(refs),chapters)
if __name__=='__main__':build()
