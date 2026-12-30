from inkbank import *
from ink import plans,out
import copy,zipfile
from datetime import datetime
import re
sr=48000;B=2000
frames=U/'frames';frames.mkdir(exist_ok=True)
page=E/'previews/ep03_grove_boards'
nav=A/'_internal/review_navigation.json'
title='第 3 集 · 谁在看我 · 林战故事板'
fmt='所有图只供故事板审看，不作视频生成参考。'
def span(s):return round(sr*s)
def ts(t):return f'{int(t//60):02d}:{t%60:04.1f}'
def url(p):return '/episode-preview?path='+rel(p)
def run(args,cwd=U):subprocess.run(['ffmpeg','-nostdin','-v','error','-filter_threads','2','-filter_complex_threads','2','-threads','3','-y',*map(str,args)],cwd=cwd,check=True)
text="""a1|111|雾里有座岛|先找船。山壁压着海，船从浪谷里露出头来。
a2|71|越过礁线|一浪越过船舷，能看见树了。
a3|57|快到了|张四抬了抬下巴，示意逍遥往前看。
a4|62|看清渡口|逍遥探身，先找能上岸的地方。
b1|70|船头贴岸|船没有停稳。他站起来，等船身回摆。
b2|35|上岸|黑靴踩实湿木，船身轻轻弹开。
b3|102|张四的叮嘱|张四在船上叫住他，逍遥回头应声。
b4|76|记住回头路|拐进林子前，他又看了一眼渡船。
c1|97|一个人进山|树冠挡住了光，潮声也越来越远。
c2|74|隔着草叶|从低矮的草丛望出去，逍遥还在赶路。先不让他发现。
d1|52|悬住的一滴水|近处一滴水挂在蕨叶尖，连鸟都不叫了。
n2|22|叶底探出一双爪子|叶片底下有什么东西在拨草。逍遥没有看见。
d2|28|草被顶开|草丛分开一道缝，水珠往下掉。
d3|46|水响|一滴水敲破树影。
c3|52|停步|逍遥循声转头，脚步声断了。
d4|77|什么也没有|循着刚才的动静看进去。树根后空空荡荡。
c4|63|被盯住的感觉|他没敢把目光挪开。
e1|66|起风了|发带吹向一侧，前面地上的叶子却动得蹊跷。
e2|58|叶尖离地|一片湿叶先立起来。
n3|53|迎着风飞|发带还在往左飘，叶子已经从他眼前向右飞了过去。
n4|39|追着叶子看|视线追过去，叶子向黑树下聚拢。
e3|54|无处落脚的叶子|他隔着空地看过去，几片叶子还浮在半空。
e4|50|手按刀柄|他盯着落叶聚拢的地方，右手搭上刀柄。
f1|39|两点暗红|湿叶底下一双眼睛睁开了。
f2|59|一堆叶子站起来|这团叶子竟长了脚。逍遥退开，给自己留出距离。
f3|51|没见过的东西|逍遥怔了一下，眼神往下落。
f4|36|拔刀|小妖压低身子，逍遥慌忙拔出长刀。
g1|19|第一扑|小妖蹬地，直冲面门。
g2|16|架住|刀身斜着格住了这一扑。
g3|47|撞退|刀险些脱手。他连退两步，总算站住了。
g4|42|一招也没学过|逍遥惊魂未定。
h4|28|握紧刀柄|手里的刀还在发颤。
h1|41|拼了|再抬眼，他下了决心。
l1|18|又来了|同样的蹬地声，比刚才更近。
l2|22|闪过|这回他向后仰倒，小妖从头顶扑了过去。
l3|19|回身劈下|小妖还没落地，逍遥转身挥刀。
o1|16|打中了|小妖被打得翻了个跟头，叶片从背上散开。
o2|28|跌进浅水|小妖摔进水洼，没了动静。
l4|67|风停了|地上只剩散叶。他喘了两口气，还以为已经结束了。
m1|57|更远的树后|他没注意到，空地那头还有东西。
m2|58|第二只|沉甸甸的阔叶底下拖出几条粗藤。
m3|39|离地的石子|粗根扎进地里，几颗小石子却离开了地面。
m4|56|风绕着它转|卷芽展开，水雾和落叶向大妖聚拢。
i3|66|风刃横过空地|风压推开水汽，从远处一路切过来。
i4|37|树皮裂开|逍遥贴着树根伏低，木屑从背上飞过。
j1|28|贴地扫来|他刚从树后跨出来，粗藤横扫过脚边。
j2|26|架开藤条|借刀身拨开藤蔓，冲到怪物跟前。
j3|22|斩藤|顺势斜劈，藤条断开。
o3|31|倒向树根|断藤甩到近处，大妖摔倒。
o4|56|退回林子|伤了根的大妖钻回树后。逍遥没有追。
j4|84|有水声|风停了。那点水声还在，光从林子深处照过来。
k1|84|林子尽头|走出树影，他得眯起眼才看得清。
k2|62|又一滴水|又一颗水珠滚落，这一次，接住它的叶子比人还大。
k3|58|看不到尽头|逍遥愣住。哪条路才通向求药的地方？
k4|159|雾里的岔路|近处的莲叶分向不同水道，几座山谷都看不到尽头。"""
def arrange(source):
 arr=[];cursor=0;counts={};tm={};begins={}
 for line in source.splitlines():
  kind,d,name,desc=line.split('|');n=int(d)
  ch='s31' if kind[0]in 'abcden' else 's32' if kind[0]in 'fghl' else 's33' if kind[0] in 'ijm' else 's32' if kind in ('o1','o2') else 's33' if kind in ('o3','o4') else 's34'
  counts[ch]=counts.get(ch,0)+1;st='st'+str(counts[ch])
  assert kind not in tm
  tm[kind]=cursor/24;begins[kind]=cursor
  arr.append(dict(id=kind,chapter=ch,t=cursor/24,end=(cursor+n)/24,shot=st,title=f'{ch.upper()} · {st} · {name}',note=desc,detail=desc,badge=f'{n/24:.2f} 秒',image=rel(frames/(kind+'.png')),referenceUse='review-only',flag='pending'))
  cursor+=n
 return arr,cursor,tm,begins
items,N,t,begins=arrange(text)
def lines():
 return [
 [t['a3']+.12,t['a4']+1.06,'瞧前头！快到了。'],
 [t['b2']+.51,t['b3']+.48,'总算靠岸了。'],
 [t['b3']+.57,t['b3']+3.33,'逍遥老弟，你可要早去早回啊！'],
 [t['b3']+3.49,t['b4']+.44,'谢谢啦！'],
 [t['d4']+.55,t['c4']+2.03,'（心声）怎么总觉得……有东西在盯着我？'],
 [t['e2']+.77,t['n4']+1.02,'（心声）那几片叶子，怎么逆着风飞？'],
 [t['f2']+1.01,t['f3']+1.61,'（心声）这、这是什么怪物？'],
 [t['g3']+.42,t['h4']+.77,'（心声）我连一招剑法都没学过……'],
 [t['h1']+.04,t['l1']-.06,'不管了，拼了！']]
def clock(t):
 n=round(t*100)
 return f'0:{n//6000:02d}:{n//100%60:02d}.{n%100:02d}'
words=lines()
def board():
 assert all(0<=a<b<=(N/24) for a,b,w in words)
 assert all(a[1]<b[0]for a,b in zip(words,words[1:]))
 for r in items:r['subtitle']=' '.join(x for a,b,x in words if a<r['end'] and b>r['t'])
 wr(U/'shots.json',dict(shots=items,frames=N,caption=words))
 head=(I/'reeds/words.ass').read_text('utf-8-sig').split('Dialogue:')[0].replace('YaHei,37,','YaHei,41,')
 (U/'speech.ass').write_text(head+''.join(f'Dialogue: 0,{clock(a)},{clock(b)},Main,,0,0,0,,{st}\n'for a,b,st in words),'utf-8-sig')
if __name__=='__main__':
 board();print(N,round(N/24,2),' '.join(k+' '+ts(t[k])for k in t if k[1]=='1'));print([[round(x,2)for x in w[:2]]for w in words])

