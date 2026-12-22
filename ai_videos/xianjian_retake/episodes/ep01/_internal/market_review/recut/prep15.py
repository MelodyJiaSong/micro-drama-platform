from pathlib import Path
rd=Path(__file__).resolve().parent
def doc(k):return (rd/(k+'14.py')).read_text('utf8')
def save(k,s):(rd/(k+'15.py')).write_text(s,'utf8')
s=doc('review').replace("from route14 import *","from cut15 import *").replace('screen14_','screen15_')
s=s[:s.index('words+=')]+s[s.index("words='\\n'.join"):]
s=s.replace('先看动态段，随后栈桥起是有声故事板，原镜号保留以定位，按放映顺序判断。','全片都是动态镜头，原镜号保留以定位，按放映顺序判断。请重点判断码头三人的接话、站位，香兰报急、跑回客栈的动线与故事因果。').replace('pairs.sort();pics=[]',"""for z in o['clips']:
 if z['at']>=start:
  for t in range(z['at']+11,z['at']+z['count']-3,23):
   if not any(abs(t-k)<9 for k,_ in pairs):pairs.append((t,z['key'][4:]+' %.2f'%(t/24)))
pairs.sort();pics=[]""")
save('review',s)
s=doc('listen').replace("parent/'mix14'","parent/'final15'").replace("用户要求第二集删改串联对白，检查剪辑有无混入旧回声、残句或对白中断。","用户确认第二集整集出片后剪辑交付，校对包括码头和报急在内的完整成片。")
save('listen',s)
s=doc('web').replace('from route14','from cut15').replace('ep02_river_mix','ep02_river_final').replace("['2','1']","['2']").replace("'browser'+'14'","'browser'+'15'")
s=s.replace("  print('movie',", """  assert len(q['chapters'])==9 and len(q['items'])==57
  for mark in [168.28, q['chapters'][-1]['t']-.37,q['duration']-1.27]:
   v.evaluate('''async (v,t)=>{v.pause();v.currentTime=t;await new Promise(r=>v.addEventListener("seeked",r,{once:true}));await v.play()}''',mark)
   pg.wait_for_function('t=>document.querySelector(".ep-player video").currentTime>t+.63',arg=mark)
   v.evaluate('v=>v.pause()')
  pg.screenshot(path=str(d/'player.jpg'),type='jpeg')
  print('movie',""")
save('web',s)
save('nav',doc('nav').replace('ep02_river_mix','ep02_river_final').replace("w/'mix14/","w/'final15/"))

