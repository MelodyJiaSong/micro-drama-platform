from common111 import *
from tools.preview_handoff import check
from tools.service_request import RequestLog
from tools.media_client import MediaClient
from audience111 import review
from copy import deepcopy
d=read(src);print(check(d),flush=True)
assert d['sha256']==read(V/'played.json')['film']==read(V/'web.json')['sha']==sha(d['video'])
if not (W/'models.json').exists():
 save(W/'models.json',RequestLog(E).invoke('media_generation_service','models',dict(route='/v1/models',purpose='按要求只补拍大叶妖扎根施风咒及下一镜过渡。战后不出片。'),lambda:MediaClient().request('GET','/v1/models',timeout=32)))
p=W/'G09B';(p/'upload').mkdir(exist_ok=True,parents=True)
assert not (p/'sent.json').exists()
files=[]
for a in read(V/'G12/manifest.json')['inputs']:
 if a['tag']=='@图片4': continue
 x=deepcopy(a);q=p/'upload'/('image%d.jpg'%(1+len(files)));shutil.copyfile(a['path'],q)
 x.update(tag='@图片'+str(len(files)+1),source=a['path'],path=rel(q))
 assert sha(q)==x['sha256']
 files.append(x)
prefix='横屏真人古装电影，雨后天光，湿冷林道如@图片1，大树在画左，青灰薄雾。青年@图片2的衣发和@图片3的脸，右手持@图片4长刀，左腰空鞘，@图片5灰布包贴右后胯。他在画左，朝右。相隔七米的画右只有一只约一人高的@图片6深绿色大叶妖，层层叶甲与卷曲藤冠，正面朝画左。前一刻藤鞭刚收，现由大叶妖主动施法。双方始终在原来的两处，方向不变。'
lines=['低位中近景只拍右侧叶妖，向左留空。根须牢牢扎进泥水，叶甲正面始终朝左。它的上半截猛地挺高，像吸进一大口气，顶上两片大卷叶一齐竖起，随即朝左前方用力一扇，大蓬青叶带着水珠离枝冲出画左。动作只做一次，身体始终不转向，急促有力。','接飞叶出框切同轴双人中全景。飞叶由右往左横掠过空地，沿途打出水痕，叶妖仍在右边扎根向左俯身。飞叶在青年右前方三米外立刻聚成一股细长、竖直的银灰色龙卷风，自下往上迅速变宽，湿叶和灰泥水汽高速旋转。青年左脚向前，重心压低，双手向右前方举刀，刀尖斜向右上，准备硬挡。切出时风柱正往左袭来，风柱与刀尖间还有一步空地，尚未碰到他。人和妖都不旋转。']
suffix='风势止于拍到刀锋之前，首次接触留给下一镜。肢体和风效细节请自然发挥。仅录叶甲展开、水滴离枝、风声逼近的同期声，无台词、音乐、画面文字或水印。'
shots=[dict(item=43+i,text=f'镜头 {43+i}（组内 '+['0.00–1.65','1.65–4.00'][i]+' 秒）'+v)for i,v in enumerate(lines)]
m=dict(id='G09B',title='展叶送风与迎击',seconds=4,prefix=prefix,shots=shots,suffix=suffix,inputs=files)
q=p/'prompt.txt';q.write_bytes(joined(m).encode());m.update(promptPath=rel(q),promptSha256=sha(q));save(p/'manifest.json',m)
plan=W/'plan.json'
save(plan,dict(groups=[m],model='seedance2.5',resolution='720p',ratio='16:9',reviewHash=sha(src),review=rel(src),cut=d['sha256'],lead=d['items'][40:42],next=d['items'][44:47],trim='原地转身段全删；格挡位置及硬接不变。叶妖消退与叫声另按实机在后期修改。',items=shots))
save(W/'scope.json',dict(directives=['还有还有s33 st3原地转圈是什么感觉第一不是原著里施法的效果，和下一个镜头衔接的也不好，这里也需要重新处理和出片'],hash=sha(plan),episodeListen=sha(I/'listen.json'),groups=keys,range='S33 st3施法及过渡到st4，沿用已审对白与音乐。仅一条4秒，战后不出片。',maxSubmissionsPerGroup=1))
review('cold',plan,'独立审稿，勿使用工具。图一实机，图二旧版视频截帧，图三是既有资产其中去掉小妖。现将旧版87.0s起原地转圈和后续风柱起势替换成以下一组。保留先挡鞭和下镜的风柱逼近再正面硬挡，机位左右与旧版一样。审查出招因果、方向、与下一镜是否衔接，是否像原作。通过或退回开头，评分1至5，200字内。\n'+joined(m),[V/'spell.jpg',V/'spin.jpg',V/'refs.jpg'])
