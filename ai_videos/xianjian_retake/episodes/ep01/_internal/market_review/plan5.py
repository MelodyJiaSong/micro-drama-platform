from src import *
from common_s import stamp
from collections import Counter
from editing import frames
from functools import lru_cache
def out(sid):return ep/'previews'/('ep02_market_'+sid.replace('-','_'))
dest=b/'pages';dest.mkdir(exist_ok=True)
def backup(f):
 p=b/'before'/f.relative_to(drama)
 if not p.exists():p.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,p)
 return p
def place(n):return next((bs/'background/yuhang').glob('bg'+str(n)+'_*/bg'+str(n)+'_*.png'))
def obj(n):return next((bs/'props').glob('p'+str(n)+'_*/p'+str(n)+'_*.png'))
@lru_cache(None)
def finger(f):return sha(f)
def sec(frame):return round(frame/24,7)
def snapshot(n,k,j=0):
 x=copy.deepcopy(items['s'+str(n),'st'+str(k)]['frames'][j]);x.pop('t')
 return x
def scenery(n):
 p=place(n);return dict(original=rel(p),image=rel(p),referenceUse='review-only')
def ref(f,name,role='场景'):return dict(**still(f),name=name,role=role)
# Keep editorial echoes in the viewing timeline only.
adds={(7,1):14,(7,2):6,(7,3):5,(7,9):8,(8,1):27,(8,2):10,(9,1):4,(9,8):4,(10,1):19,(11,1):6,(12,1):38,(12,3):12,(13,1):9,(13,6):6,(14,1):58,(14,5):6,(15,1):6,(16,5):24,(16,8):5,(16,9):25}
firsts={(14,1):scenery(48)}
cutaways={
(7,2):[(2.05,snapshot(7,2,1)),(5.68,snapshot(7,2,2)),(8.51,snapshot(7,2))],
(8,5):[(3.48,snapshot(8,6)),(5.34,snapshot(8,5))],
(8,7):[(2.13,scenery(60)),(5.85,snapshot(8,7)),(9.39,snapshot(8,8)),(11.21,snapshot(8,7))],
(8,9):[(3.32,snapshot(8,5)),(5.35,snapshot(8,9))],
(9,4):[(3.2,snapshot(9,6)),(4.95,snapshot(9,4))],
(9,6):[(2.4,snapshot(9,4)),(4.23,snapshot(9,6))],
(9,8):[(3.23,snapshot(9,7)),(4.92,snapshot(9,8))],
(10,2):[(2.58,snapshot(10,4)),(4.8,snapshot(10,2))],
(11,4):[(3.68,snapshot(11,3))],
(12,1):[(1.68,scenery(60)),(3.15,snapshot(12,1))],
(13,2):[(3.19,snapshot(11,4)),(5.06,snapshot(13,2))],
(13,5):[(2.58,snapshot(13,4)),(3.8,snapshot(13,5))],
(14,1):[(3.15,snapshot(14,1,1))],
(16,5):[(1.23,snapshot(16,5,1))],
(16,7):[(2.11,snapshot(16,6)),(3.48,snapshot(16,7))],
(16,8):[(3.11,snapshot(7,7))],
(16,9):[(1.82,snapshot(16,9))]}
firsts[16,9]=snapshot(16,8)
notes={
 (7,2):'婶婶只字不提酒。她说到菜市场和船家，逍遥眼前掠过鱼棚、码头，目光又落回她脸上。',
 (7,3):'案上给的是买虾的五十文，铜钱穿成一串。客人的红绳钱袋还收在衣内。',
 (8,5):'旺财嫂凑近来福婶，说起老王生病的事。她等对方猜下去。',
 (8,7):'说到小虎远赴仙灵岛，水雾里闪过一截陌生的木栈桥。回到井边，逍遥也在听。',
 (8,8):'来福婶在身后夸小虎。逍遥脚步慢了一拍，回过头。',
 (9,4):'才听说小虎给父亲求到仙丹，他本人却只惦记掏鸟窝。逍遥低头听他央求。',
 (9,8):'绿衣孩子摇绳领唱。唱到日上三竿，逍遥听出是在唱自己，回头看树下的孩子。',
 (10,2):'丁伯撑着短锄，朝左边的逍遥提起婶婶。逍遥蹲在同一条田埂上听，笑意渐收。',
 (10,4):'逍遥看向画右的丁伯，收起笑，老老实实地应声。',
 (11,4):'秀兰说到大姐天没亮就煮的甜粥，热气里掠过一把陶勺，再切回她忍着笑的脸。',
 (12,1):'看见药柜旁候诊的老人，逍遥想起井边那句“所有大夫都说没得医了”。仙灵岛的栈桥一闪而过，眼前又是药铺。',
 (12,3):'逍遥刚想问问仙丹，老人和大夫已经把他当成来买药的了。',
 (13,2):'香兰终于说出早晨没说出口的事。镜头带回秀兰提过的那一锅粥。',
 (14,1):'沿河望见早市和石阶，再切近一尾刚卖出的鱼。鱼有货，虾呢？',
 (14,4):'鱼嫂向逍遥解释海上的风浪，目光带向河面，再落回摊前。',
 (15,5):'逍遥从肉案旁走开，拐到隔壁的瓜果摊。',
 (16,5):'果摊留下买果的铜钱。一枚红果从荷叶包里装进随身的布袋，露出一小截果皮。',
 (16,7):'老杨夸小虎为父求药。逍遥望向摊后，刚才想顶嘴的劲头没了。',
 (16,8):'“要是我婶婶也遇到这种事……”话到嘴边，他想起早上忙在两口灶之间的婶婶。',
 (16,9):'先看逍遥抬眼说完“我也会去”，再把目光送向空栈桥和远海。'}
def build():
 for f in [nav,bp,cc,reg,ep/'README.md',*[n/'audio_preview.json' for n in pages.values()]]:backup(f)
 if (b/'pickup/use.json').exists():adds[8,2]=read(b/'pickup/use.json')['extra']
 book=copy.deepcopy(orig);s0=0;voices=[];offsets={}
 for m,n in zip(book['chapters'],ns):
  m['t']=sec(s0);sid=m['id'];assert sid=='s'+str(n)
  rows=[r for r in book['items']if r['chapter']==sid]
  dialogue=[r for r in book['cues']if r['chapter']==sid]
  assert len(rows)==len(scs[n-7]['shots'])
  for k,r in enumerate(rows,1):
   uk=(n,k);prev=items[sid,r['shot']];assert r['shot']=='st'+str(k)
   delta=adds.get(uk,0);start=s0;s0+=frames(prev['end']-prev['t'])+delta
   r.update(t=sec(start),end=sec(s0),badge='%.2f 秒'%((s0-start)/24),detail=notes.get(uk,r['detail']))
   r['note']=r['detail']+'｜分镜仅供审看。人物、场景和道具另列在候选参考里。'
   frames0=[(0,firsts.get(uk,snapshot(n,k)))]+cutaways.get(uk,[])
   r['frames']=[dict(v,t=sec(start+frames(off)),referenceUse='review-only')for off,v in frames0]
   r['image']=r['frames'][0]['image']
   refs=r['referencePacks'][0];imgs=refs['images']
   if n==14:
    imgs[0]=ref(place(9 if k==1 else 43),'余杭水岸'if k==1 else'河堤摊位 · 只取棚檐和石岸')
   if n==16 and k==9:imgs[0]=ref(place(9),'余杭水岸')
   if any(x['name']=='李逍遥'for x in imgs) and not any(x['name']=='白色店巾'for x in imgs)and uk!=(7,9):
    imgs.append(ref(obj(5),'白色店巾','道具'))
   if uk==(7,9):imgs[:]=[x for x in imgs if x['name']!='白色店巾']
   if n==16 and k in (1,2,3,4,5):imgs.append(ref(obj(21),'随身鲜果','道具'))
   if uk==(16,9):
    imgs.extend(copy.deepcopy([x for x in items['s16','st8']['referencePacks'][0]['images']if x['name']=='李逍遥']))
    imgs.append(ref(obj(5),'白色店巾','道具'))
   for j,x in enumerate(imgs,1):x.update(tag='@图片'+str(j),**still(root/x['path']))
   refs['label']='候选参考 · 未提交'
   offsets[sid,r['shot']]=r
  assert len(dialogue)==len(old[n]['voices'])
  for v,x in zip(dialogue,old[n]['voices']):
   r=offsets[sid,v['shot']];z=items[sid,v['shot']]
   assert v['who']==x['who']and v['text']==x['text']
   off=x['offset']+orig['chapters'][n-7]['t']-z['t']
   f=root/x['path'];assert finger(f)==x['sha256']
   a=x['words'][0]['start'];e=x['words'][-1]['end'];voicepad=({(7,'st1'):.43,(9,'st1'):.1,(11,'st1'):.18,(15,'st1'):.2}).get((n,v['shot']),0)
   if x['id']=='s8_02'and (b/'pickup/use.json').exists():
    u=read(b/'pickup/use.json');f=root/u['path'];assert sha(f)==u['sha'];off=u['offset'];a=u['on'];e=u['off']
   t0=r['t']+off+voicepad
   if x['id']=='s8_02':e=4.29+(e-4.29)/.92
   v.update(t=round(max(r['t'],t0+a-.12),4),end=round(min(r['end'],t0+e+.17),4))
   assert v['end']-v['t']>.11 and t0+a>=r['t']-.025 and t0+e<=r['end']+.04,(x['id'],r['t'],r['end'],t0+a,t0+e)
   voices.append(dict(id=x['id'],speaker=v['who'],text=v['text'],path=rel(f),sha=finger(f),at=t0,begin=a,end=e))
 book['duration']=sec(s0);book['navigation']=[];book['links']=[]
 book['notes']=[dict(title='本集审看',items=['“故事板”是给人看的剪辑。切到“模型参考”可按同一时间轴看候选定妆、场景和道具。尚未提交拍摄。','前半集留意井边传闻和小虎的反差，后半集看它怎样变成逍遥对婶婶的承诺。'])]
 book['tagline']='出门替婶婶买虾，逍遥却一路听人说起另一个孩子。'
 for sid,f in pages.items():
  o=out(sid);(o/'_internal').mkdir(parents=True,exist_ok=True)
  if sid=='s7-s16':p=copy.deepcopy(book)
  else:
   n=int(sid[1:]);p=section(book,n,n)
   p['title']=page(f)['title'].split(' · X48')[0];p['tagline']=scs[n-7]['question'];p['notes']=p['notes'][:1];p['notes'][0]['items']=p['notes'][0]['items'][:1]
  p.update(audio=rel(o/'_internal/market.m4a'),version=o.name,downloads=[dict(label='下载双版预览与字幕',file='market_review.zip')])
  save(dest/(sid+'.json'),p)
 save(b/'voices.json',voices);print(book['duration'],len(voices),sum(len(i['frames'])for i in book['items']))
if __name__=='__main__':build()
