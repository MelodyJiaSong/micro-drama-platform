from common114 import *
from copy import deepcopy
import math,re
def pack(d):
 source=d['groups'];layout=W/'lotus.blend';geometry=read(W/'layout.json')
 slots={i['n']:i for i in geometry}
 # The indices are scoped to each parent's image list. Limit each request to nine images.
 split={5:[(7,'12345'),(11,'12345')],12:[(14,'1256'),(16,'123456')],17:[(20,'12345'),(22,'12345')],23:[(25,'123456'),(27,'1256')],
 28:[(30,'1256'),(34,'12356')],35:[(37,'123456'),(38,'123467'),(41,'123467')],
 44:[(45,'123456'),(48,'123456')],49:[(51,'123567')],52:[(53,'1234567'),(55,'12467')],
 56:[(59,'12345'),(61,'123467'),(64,'123467')],65:[(67,'123567'),(68,'124578')],
 69:[(71,'123467')],78:[(79,'125'),(82,'123456')],86:[(88,'123456'),(91,'12346')]}
 extra={1:'只见地面枯叶。大妖已消失，两只小妖已经倒下，不会复活。',3:'林口小径接石堤。石堤到池中就断开。',5:'这是第一次试叶。',12:'起点八角台四块灰砖全暗。',17:'双脚踏上后铜褐叶才移动。',23:'第一尊在窄堤。临行的嘱咐只作为后期回忆出现。',28:'单颗白莲子取去后莲蓬一直空着，裂柱的粉色花瓣没有挪动。',35:'第二尊在东折堤，倒塌后切远景，南折堤上另有完整第三尊。',42:'雾中有白色石衣的倒影。',44:'白玉观音保持完好，锤停在半空，台座刻「苦海无涯 回头是岸」。',49:'回忆只出现客栈病榻上的婶婶。',52:'第四尊碎后才露第五尊，两块大台隔着深水，没有直路。',56:'从第四尊退回，到第五尊须经两片青叶。第五尊碎，木柄裂开但没断。',65:'黄纸五张收进同一布包。没有施法。',69:'第六尊在两侧临水的窄折堤。石甲先裂锤柄才折。',72:'留在堤上的断锤不再出现。桥还没有升起。',76:'锤已留在岸上，水面没有桥。',78:'水中是观音倒影。刻字、空莲蓬和初登八角台只在回想里重现。',83:'脚还没踏回中心，十字缝只透出微光。',86:'只有重踩砖心后白柱才由近及远升起，连成单列齐平石路。',92:'只有青年一人，桃林外的水声来自画外。'}
 noactor={3,46,50,79}
 last={};used=set();result=[]
 for g in source:
  old=g['shots'];first=old[0]['item'];start=first;imgs=[r for r in g['inputs'] if r['kind']=='image']
  for p,(end,selection)in enumerate(split.get(first,[(old[-1]['item'],''.join(str(j+1)for j in range(len(imgs))))])):
   group=deepcopy(g);gid=g['id']+('-'+str(p+1) if len(split.get(first,[]))>1 else '')
   group['id']=gid;sub=[z for z in old if start<=z['item']<=end];assert sub
   items=d['items'][start-1:end];t0=items[0]['t'];length=items[-1]['end']-t0
   group['seconds']=max(4,math.ceil(length));group['shots']=[];group['inputs']=[]
   if gid!=g['id']:group['title']=items[0]['title'].split(' · ')[-1]
   group['space']=dict(place='水阵与相邻林道',layout=rel(layout),sha256=sha(layout),mode='image')
   folder=W/'spatial'/gid;folder.mkdir(exist_ok=True,parents=True)
   refs=group['inputs'];voices=[];tags=[]
   for j,k in enumerate(selection,1):
    ref=deepcopy(imgs[int(k)-1]);ref['tag']='@图片'+str(j);refs.append(ref)
    tags.append(ref['tag']+' '+ref['name'])
   if first==35 and start==38:group['title']='第二尊彻底塌落'
   if first==35 and start==39:group['title']='南折堤上的第三尊'
   for j in range(start,end+1):
    i=slots[j];r=d['items'][j-1];n=i['original'];cam=i['cam'];focus=i['target'];x=i['anchor'];dx=x[0]-focus[0];dy=x[1]-focus[1]
    side=dx*(focus[1]-cam[1])-dy*(focus[0]-cam[0]);angle='俯视' if i['high']>1.09 else '平视略俯' if i['high']>.33 else '近水平'
    pos='画面中部'if abs(side)<.09*i['zoom']**2 else '画面偏右'if side>0 else '画面偏左'
    who='婶婶'if j==50 else ('回忆中的青年'if j in (80,81,82)else '青年')
    ground=i['contact'];change={}
    if j in noactor and j!=50:contacts={};position=angle+'，画面中心为'+{3:'林口与石堤',46:'观音座正面',79:'旧刻字后四字'}[j]
    else:
     contacts={who:ground}
     position=angle+'，'+who+'在'+ground+'，'+pos
     if who in last and last[who]!=ground:
      change[who]=i['change'] or ('回到现实，沿原路抵达'+ground)
     last[who]=ground
    if j==50:position='回忆中婶婶仰卧在床上，头在枕边'
    tag='@图片'+str(1+len(refs))
    view=W/'blocking'/('%03d.png'%j)
    assert sha(view)not in used,j
    used.add(sha(view))
    refs.append(dict(tag=tag,kind='image',role='本镜位置图，仅限站位、承重面和相机方向',name=f'第{j}镜 · '+ground,path=rel(view),bytes=view.stat().st_size,width=768,height=432,sha256=sha(view)))
    aa=(r['t']-t0)*group['seconds']/length;bb=(r['end']-t0)*group['seconds']/length
    text=f'镜头 {j}（组内 {aa:.2f}–{bb:.2f} 秒）{tag} {position}。'+''.join(s+'。'for s in change.values())+r['detail']
    group['shots'].append(dict(item=j,text=text,staging=dict(view=tag,positions=position,contacts=contacts,changes=change)))
    if n in (13,15,22,23,25,47,102,142):voices.append(d['lines'][str(n)])
   assert len(refs)<=9,(gid,len(refs))
   prefix='横屏古装真人电影。雨后散射光，水面与衣料真实自然。'+'，'.join(tags)+'。青年高马尾，米色短衫，灰麻包贴右胯，长刀在左腰鞘内。'
   if first==1:prefix=g['prefix']
   if 5<=first<92:prefix+='白柱与薄雾隔开远处水道。相连青叶受力起伏，铜褐叶才会载人。'
   if any('石武士'in z['name']for z in refs):prefix+='青石武士通高3.25米，青年1.78米，双脚同一平面。头顶约到石像腰带。单镜只见一尊完整石武士。'
   prefix+=extra[first]+'每镜指定的位置图只定机位、站位和支撑关系，白人偶为主角。不照搬人偶、图示色或标记。人物图只定长相装束，表情、手脚、惯性按真人表演。'
   if voices:
    refs.extend(deepcopy([r for r in g['inputs']if r['kind']=='audio']));assert refs[-1]['kind']=='audio'
    prefix+='青年对白只用@音频1的音色。'
   for ref in refs:
    path=folder/'upload'/(ref['kind']+ref['tag'][3:]+Path(ref['path']).suffix)
    path.parent.mkdir(exist_ok=True)
    if not path.exists()or sha(path)!=ref['sha256']:shutil.copyfile(ref['path'],path)
    assert sha(path)==ref['sha256'];ref['path']=rel(path)
   group['prefix']=prefix;group['suffix']='保留同期环境与动作声，无配乐、字幕、水印。'+('只说以下台词，每句一次，不念石上其他文字。'+' '.join(voices) if voices else '无人开口，回忆声留给剪辑。')
   if first==1:group['prefix']=group['prefix'].replace('长刀在左腰鞘内。','')
   txt=folder/'prompt.txt';txt.write_bytes(joined(group).encode());group.update(promptPath=rel(txt),promptSha256=sha(txt))
   result.append(group);start=end+1
 assert len(used)==95
 d['groups']=result
 save(W/'spatial.json',d)
 return d
if __name__=='__main__':
 d=pack(read(W/'draft.json'));print(len(d['groups']),sum(g['seconds']for g in d['groups']),sum(len(g['inputs'])for g in d['groups']))

