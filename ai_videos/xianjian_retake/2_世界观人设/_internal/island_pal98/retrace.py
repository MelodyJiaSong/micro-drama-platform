"""独立重新打通先前探路的路径，保留完整响应，禁止忽略事件或角色造成的差异。"""
from sitewalk import *
for key,name in [('shuiyue_single','sanctuary_stable'),('stonegate','stonegate')]:
 template=read(root.parent/'bed689/game'/('walkable_'+key+'.json'))
 stage=root/'traversal'/name
 if (stage/'survey.json').exists():continue
 path=drama/template['checkpoint']
 assert sha(path)==template['sha']
 p=Play(path,stage)
 try:
  area,now=p.act('\n'.join(['R','G....',*['G'+i+'....' for i in template['warmup']]]),True)
  assert area==template['map']
  reach={now};walls=set();trace=[]
  for i,(prev,nxt,expect)in enumerate(template['trace']):
   assert tuple(prev)==now
   m,to=p.act('G'+str(nxt)+'....',i%31==0)
   assert m==area and to==tuple(expect),(i,m,to,prev,nxt,expect)
   trace.append([now,nxt,to])
   if to==now:walls.add(tuple(a+b for a,b in zip(now,dirs[nxt])))
   else:reach.add(to)
   now=to
  doc=dict(map=area,checkpoint=template['checkpoint'],sha=sha(path),engine=sha(game/'pal_rec.exe'),warmup=template['warmup'],seen=sorted(reach),blocked=sorted(walls),trace=trace)
  pts,obs=check_grid(doc);dump(stage/'survey.json',doc)
  print(name,len(pts),len(obs),len(trace),flush=True)
 except Exception as e:print(name,repr(e),flush=True)
 finally:p.close()