from touch17 import *
from common_s import work
from viewer import ask
o=read(out/'edit.json');rec=read(out/'verified_all.json');f=out/'all.mp4';assert sha(f)==rec['sha']
pairs=[]
for z in o['clips']:
 a=z['at'];n=z['count']
 for dt in ([4,n//2,n-5]if n>=44 and z['ix']>=0 else [n//2]):
  t=a+dt
  name=next(j['shot']for j in o['items']if j['t']<=t/24<j['end'])
  pairs.append((t,name+' %.1f'%(t/24)))
pairs.extend([(int(o['chapters'][1]['t']*24+5),'Buckets'),(round(o['chapters'][-1]['t']*24-66),'Wharf')])
for j in o['items']:
 t=round(j['photoAt']*24)
 if not any(abs(t-k)<11 for k,_ in pairs):pairs.append((t,j['shot']+' %.1f'%(t/24)))
for z in o['clips']:
 if z['at']>=start:
  for t in range(z['at']+11,z['at']+z['count']-3,23):
   if not any(abs(t-k)<9 for k,_ in pairs):pairs.append((t,z['key'][4:]+' %.2f'%(t/24)))
for f0 in [23,405,526,1023,1052,1690,2067,2316,2351,2527,2567,2644,3031,3058,3275,3323,3356,3523,3582,3927,3968,4046,4084,4184,4280,4619,4657,4848,4856,5215,5560]:
 for t in (f0-3,f0+3):
  if not any(abs(t-k)<4 for k,_ in pairs):pairs.append((t,'%.2f'%(t/24)))
for _,at,pre,tail,style,key,note in ramps:
 for t in [at-pre-1,at-pre+(pre+tail)//2,at+tail+1]:
  if not any(t==k for k,_ in pairs):pairs.append((t,'%.2f'%(t/24)))
pairs.sort();pics=[]
for j in range(0,len(pairs),48):
 subset=pairs[j:j+48];name='screen17_'+rec['sha'][:7]+'_'+str(j)
 imgs=take(f,[k for k,_ in subset]);sheet(name,imgs,subset,6,228);pics.append(rd/(name+'.jpg'))
words=['%.2f %s %s'%(x['a'],x['speaker'],x['text'])for x in o['cues']]
words='\n'.join(sorted(words,key=lambda s:float(s.split()[0])))
brief='你是这次唯一一位独立观众，之前一集末尾婶婶在厨房喊逍遥过来。只据以下成片抽帧和对白（时刻为秒）审看这一集。从左到右从上到下。全片都是动态镜头，原镜号保留以定位，按放映顺序判断。几处换景有短叠化，叠化中间帧只持续一瞬。请重点审看动作是否容易理解，画面切换的动机是否自然、井边到小虎再到摊主的空间和动机、从摊位到鱼市的视线、码头三人的接话和站位，香兰报急、跑回客栈的动线与故事因果。能否看懂这段故事，愿不愿继续看？路过的人为何接话、转场动机、物件、动作、情绪铺垫和最后的消息都要审视。区分确实的硬伤和没有足够证据的风险。请用“通过”或“不通过”开头，给证据，350字以内。不声称听过录音或看到抽帧以外的动作。不调用工具。'+chr(10)+words
tag='episode02_river_'+rec['sha'][:14]
ask(tag,brief,pics);doc=read(work/(tag+'.json'));assert doc['source']==sha(root/doc['evidence'])
save(out/'screen.json',dict(sha=sha(f),result=doc))
