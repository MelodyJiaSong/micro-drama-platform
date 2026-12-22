from pathlib import Path
p=Path(__file__).resolve().parent
for s in ['review','publish','boundaries','web','nav','report']:
 x=(p/(s+'16.py')).read_text('utf-8-sig')
 x=x.replace('from research16 import *','from touch17 import *').replace('flow16/','touch17/').replace('ep02_river_flow','ep02_river_soft').replace("screen16_","screen17_")
 if s=='publish':
  x=x.replace('ep02_river_final','ep02_river_flow').replace('衔接修订','转场精剪').replace('从井边到菜市，先听见小虎叫人再看见他。鱼市和码头顺着逍遥的目光走。','晨光、院门、井边、鱼摊和河岸采用短叠化。转场从下一场画面开始出现时计入下一段。')
  x=x.replace("dict(label='灶间到鱼市',href=link(pg/'ep02_market_mix'))","dict(label='下一集 · 仙灵岛 · 有声故事板',href=link(pg/'ep03_arc_v4')+'&audio=1')").replace('links=links,notes=notes','navigation=links,notes=notes')
 if s=='review':
  x=x.replace('pairs.sort();pics=[]',"""for _,at,pre,tail,style,key,note in ramps:
 for t in [at-pre-1,at-pre+(pre+tail)//2,at+tail+1]:
  if not any(t==k for k,_ in pairs):pairs.append((t,'%.2f'%(t/24)))
pairs.sort();pics=[]""")
  x=x.replace('请重点审看画面切换是否自然、','几处换景有短叠化，叠化中间帧只持续一瞬。请重点审看动作是否容易理解，画面切换的动机是否自然、')
 if s=='web':
  x=x.replace('for mark in [168.28,','for mark in [18.31,43.34,69.87,149.1,168.28,216.84,')
  x=x.replace('pg.screenshot(path=',"""print('cross-links',pg.locator('.ep-links a').evaluate_all('links=>links.map(a=>a.getAttribute("href"))'),flush=True)
  pg.screenshot(path=""")
 if s=='report':
  x=x.replace("assert bo['single_frames']==read(final/'boundaries.json')['single_frames']","assert set(bo['single_frames'])<=set(read(base16/'boundaries.json')['single_frames'])")
  x=x.split('changed=sum')[0]+"""assert o['cues']==cut16['cues']and o['clips']==cut16['clips']
assert read(out/'listening.json')['identical_stream']==rec['streams']['a:0']
for j,at,pre,tail,style,key,note in ramps:
 assert abs(next(it['t'] for it in p['items']if it['shot']==key)*24-at+pre)<.0001
ix=sorted(set(k for j,at,pre,tail,style,key,note in ramps for k in range(at-pre-3,at+tail+4)))
q=take(f,ix);g={i:cv2.resize(x,(112,63),interpolation=cv2.INTER_AREA)for i,x in q.items()}
ms=[]
for j,at,pre,tail,style,key,note in ramps:
 delta=[round(float(cv2.absdiff(g[k],g[k-1]).mean()),2)for k in range(at-pre-1,at+tail+3)]
 print(style,delta);assert max(delta)<21
 ms.append(dict(at=at,style=style,change=delta))
save(out/'transition_review.json',dict(sha=sha(f),previous=sha(master16),slow=mov,cues=len(o['cues']),dissolves=ms,streams=rec['streams'],browser=sha(out/'browser15.json'),source_asr=sha(out/'listening.json'),viewer=sha(out/'screen.json')))
print('checked',len(o['cues']),rec['sha'])
"""
 (p/(s+'17.py')).write_text(x,'utf8')
