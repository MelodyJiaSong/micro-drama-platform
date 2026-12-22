from join9 import *
from scan9 import take,sheet
from common_s import work
from viewer import ask
rec=read(rd/'decode.json');f=rd/'episode.mp4';assert sha(f)==rec['episode']['sha']
pairs=[]
for x in q['items']:
 n=round(24*x['photoAt']);pairs.append((n,'%s %.2f'%(x['shot'],n/24)))
for i,x in enumerate(q['clips']):
 for n in (x['at']+2,x['at']+x['count']-3):
  if all(abs(j-n)>10 for j,label in pairs):pairs.append((n,'%.2f'% (n/24)))
for x in read(rd/'boardlist.json')['list']:
 n=q['frames']+x['at']+x['count']//2;pairs.append((n,x['key']+' '+str(round(n/24,2))))
pairs.sort()
lim=48;pics=[]
for j in range(0,len(pairs),lim):
 subset=pairs[j:j+lim];name='cold_'+rec['episode']['sha'][:8]+'_'+str(j)
 imgs=take(f,[k for k,_ in subset]);sheet(name,imgs,subset,6,226);pics.append(rd/(name+'.jpg'))
words='\n'.join('%.2f %s %s'%(x['a'],x['speaker'],x['text'])for x in q['cues'])+'\n'+'\n'.join('%.2f %s %s'%(x['t']+q['frames']/24-v3['chapters'][10]['t'],x['who'],x['text']) for x in v3['cues'] if int(x['chapter'][1:])>=17)
for ln in read(rd/'tail.json')['inserts']:words+='\n%.2f 李逍遥%s %s'%(ln['t']+q['frames']/24,'' if ln['voiced'] else '（暂用字幕）',ln['text'])
words='\n'.join(sorted(words.splitlines(),key=lambda row:float(row.split()[0])))
brief='你是唯一独立冷眼观众。以下为第二集《我也会去》导演审看版，接在酒客约好教少年剑术、他听到婶婶呼唤之后。只据成片抽帧和对白审查，不调用工具。依次从左到右、从上到下。S7-16 动态片，S17-22 为有声静态故事板，S19 st2-4 和 S20 st5 四句及下文标出的“暂用字幕”仅字幕，均已知。判断观众能看懂、愿意看下去吗？重点核对人物方向、手上道具、买虾、地点转移、片尾回扣。区分可确认的重大错误和疑虑，不声称听过音频或看过未提供的过程。以通过或不通过开头并列证据，350字内。\n'+words
tag='screen_ep02_'+rec['episode']['sha'][:14]
ask(tag,brief,pics);doc=read(work/(tag+'.json'));assert doc['source']==sha(root/doc['evidence'])
save(rd/'review.json',dict(sha=sha(f),result=doc))
