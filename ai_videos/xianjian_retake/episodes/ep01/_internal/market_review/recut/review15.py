from cut15 import *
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
pairs.sort();pics=[]
for j in range(0,len(pairs),48):
 subset=pairs[j:j+48];name='screen15_'+rec['sha'][:7]+'_'+str(j)
 imgs=take(f,[k for k,_ in subset]);sheet(name,imgs,subset,6,228);pics.append(rd/(name+'.jpg'))
words=['%.2f %s %s'%(x['a'],x['speaker'],x['text'])for x in o['cues']]
words='\n'.join(sorted(words,key=lambda s:float(s.split()[0])))
brief='你是这次唯一一位独立观众，之前一集末尾婶婶在厨房喊逍遥过来。只据以下成片抽帧和对白（时刻为秒）审看这一集。从左到右从上到下。全片都是动态镜头，原镜号保留以定位，按放映顺序判断。请重点判断码头三人的接话、站位，香兰报急、跑回客栈的动线与故事因果。能否看懂这段故事，愿不愿继续看？路过的人为何接话、转场动机、物件、动作、情绪铺垫和最后的消息都要审视。区分确实的硬伤和没有足够证据的风险。请用“通过”或“不通过”开头，给证据，350字以内。不声称听过录音或看到抽帧以外的动作。不调用工具。'+chr(10)+words
tag='episode02_river_'+rec['sha'][:14]
ask(tag,brief,pics);doc=read(work/(tag+'.json'));assert doc['source']==sha(root/doc['evidence'])
save(out/'screen.json',dict(sha=sha(f),result=doc))
