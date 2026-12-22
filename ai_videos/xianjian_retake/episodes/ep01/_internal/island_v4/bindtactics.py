from scout import *
pp=E/'previews';bp=A/'_internal/continuity.json';npth=A/'_internal/review_navigation.json'
z=rd(I/'enemyvid/published.json')
pre={p:p.read_bytes()for p in (bp,npth)}
b=rd(bp);n=rd(npth)
for p in pre:
 bak=I/('before_moves_'+p.name)
 if not bak.exists():bak.write_bytes(pre[p])
groups=[pp/('foe_study_'+str(q))for q in range(1,6)]
for j,d in enumerate(groups):
 page=rd(d/'preview.json');page['navigation']=[dict(label=rd(e/'preview.json')['title'],href='/episode-preview?path='+rel(e))for e in groups if e!=d]
 wr(d/'preview.json',page)
 n['sourceReels']=[s for s in n['sourceReels']if s['path']!=rel(d)]
 assert not any(t['id']=='g'+str(90+j)for t in n['sourceReels'])
 n['sourceReels'].insert(5+j,dict(id='g'+str(90+j),path=rel(d),collection='各地对手 · 原速拆招',title=page['title']))
counter=next(k for k in b['groups']if k['id']=='counter')
docs=['# 敌方动作手册','','先看原速片段，确认是谁先动，何处发力，何时打中或落空。再对照下表选择拍法。表里的招式名、防守和拆招都是影视提案，游戏里看不到的动作不能当成实机事实。','','## 编排前先查','','- 每次遇到新对手，先在原有资产卡登记正侧背、比例、场地和回合。保留原片、出招前中后帧、受击或落空、回位与实测的防御。没有证据就写待补。','- 记录攻击距离、方向、前兆、命中与收势，分开写敌人如何自保和主角如何接招。把本场已学招数、使用的道具、受伤与断掉的肢体接到下一拍。','- 复杂动作先做原速白模。逐帧看脚是否踩实、剑是否接触、下一击有无预兆。慢放只作核对。','','## 林战与梦境','']
for group,name,key in [('islefoes','绿叶小妖','leafimp'),('islefoes','绿叶妖精','leafspirit'),('cast','罗刹鬼婆','c40')]:
 docs+=['- ['+name+'](http://localhost:8766/drama?drama=ai_videos%2Fxianjian_retake&deck='+group+'&id='+key+')']
for d in groups:
 docs+=['','## '+rd(d/'preview.json')['title'],'','[原速连看](http://localhost:8766/episode-preview?path='+rel(d)+')','','| 角色与拟拍招式 | 出手与回收 | 防御设计 | 如何应对 |','|---|---|---|---|']
 for v in z:
  if v['preview']!=rel(d):continue
  card=next(c for c in counter['cards']if c['id']==v['id'])
  assert card['images'][1]['path']==v['frames'][1]['image']
  card['summary']='拟拍「'+v['title']+'」　'+v['attack']+'。'
  card['evidence']=card['evidence'].split('  防守提案')[0]+'  防守提案 · '+v['defense']+'。  拆招 · '+v['response']+'。防守与拆招为改编，游戏表现见原速实录。'
  card['sources']=[dict(label='原速 · '+v['scene']+' · '+str(round(v['event'],2))+' 秒',path=v['frames'][1]['image'],replay=dict(time=v['offset'],video=v['preview']+'/game.mp4'))]+[s for s in card['sources']if s.get('replay',{}).get('video')!=v['preview']+'/game.mp4']
  docs+=['| ['+v['name']+'](http://localhost:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=counter&id='+v['id']+') · '+v['title']+' | '+v['attack']+' | '+v['defense']+' | '+v['response']+' |']
assert len(z)==len(counter['cards'])==36
for p,v in [(npth,n),(bp,b)]:
 tmp=p.with_suffix('.newactions');wr(tmp,v);assert pre[p]==p.read_bytes();tmp.replace(p)
(A/'敌方动作手册.md').write_text('\n'.join(docs)+'\n','utf8')
print(len(z))
