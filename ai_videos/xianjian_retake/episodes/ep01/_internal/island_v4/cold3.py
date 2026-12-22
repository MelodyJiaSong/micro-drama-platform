import sys
from scout import I,O
sys.path.insert(0,str(I.parent/'market_review/recut'))
from river11 import *
from direction import G
import viewer
viewer.directory=root/'.audit/adhoc_agents/2026-12-22/ep03-island'
viewer.directory.mkdir(exist_ok=True,parents=True)
viewer.work=I
battle='act'in sys.argv
run11=I/('battle' if battle else 'drama')
g=promptmap();images={};texts=[];packs={};keys=read(run11/'keys.json')
for k in keys:
 j=g[k];p=pack6(k);m=read(p/'manifest.json')
 assert shot_pack.state(p,j)=='ok'and not shot_pack.model_problems(j,'seedance2.5'),k
 r=reference_use.inspect_pack(root,ep,p,m);assert not r,(k,r)
 packs[k]=sha(p/'manifest.json')
 for x in m['refs']:
  if x['kind']=='image':images.setdefault(sha(p/x['upload']),(x['key'].split('_')[0],p/x['upload']))
 texts.append((p/'prompt.txt').read_text('utf8'))
G[37][-1]=(5,[],G[37][-1][2]+"最后石路通向两根高出水面的独立石柱，如一道敞开的水门，外接大海。这是整座岛屿的阵门。")
word='\n'.join(f"S{k} {desc}" for k,es in G.items() if (32<=k<=37)!=battle and not (battle and k in (23,24)) for _,_,desc in es)
brief='你是唯一独立观众。上集逍遥在码头问虾，听香兰报急，跑进自家客栈。本集从上楼开始。按23到43顺序阅读。以下先列衔接场次梗概，后给本批拍摄全稿与参考图缩略图。审本批剧情是否看得懂，愿不愿追下去，空间、眼神、物件和进入下一场的动机有没有确证的断裂。区分必须修改与仅存执行风险。以通过或不通过开头，给证据，限350字。不调用工具，不读写文件，不声称已看成片或听过音频。\n'+word+'\n'+'\n'.join(texts)
if battle:
 rows=read(I/'drama/timeline.json')
 word='\n'.join(k+' '+v['story']for k,v in rows.items()if k not in keys)
 brief='你是本轮唯一独立观众。上集逍遥在市集买过红果，听到婶婶出事赶回家。这次分两批拍摄，按场次23到43读。先列已经在拍的衔接场次，随后是待拍的14组完整剧本与参考图。请独立判断故事是否清楚、是否愿意看下去，尤其审待拍场次受力和道具连续性。图片是独立定妆，时间次序按文字调度。只判断必改的明确矛盾，另列执行风险。以通过或不通过开头，附证据，350字内。不调用工具，不读写文件，不声称看过视频。\n'+word+'\n'+'\n'.join(texts)
h=hashlib.sha256(brief.encode()).hexdigest()[:12];pics=panel(list(images.values()),run11/('qc_'+h+'_'),275,175,4,20)
tag='ep03_island_'+h;ask(tag,brief,pics);r=read(I/(tag+'.json'));assert sha(root/r['evidence'])==r['source']
save(run11/'cold.json',dict(packs=packs,report=r,brief=h,images=[rel(f)for f in pics]))
