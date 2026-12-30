from reedtail import *
from functools import lru_cache
digest=lru_cache(None)(sha)
summary=rd(W/'validated.json');timeline=rd(W/'timeline.json')
initial=rd(E/'previews/ep03_rescue_v2/_internal/edits.json')
origin={round(j['t']*24):j for j in initial['shots']if round(j['t']*24)<3905}
applied=set();edl=[];prev=0
assert len(origin)==38
for i,x in enumerate(v['items']):
 a=round(x['t']*24);b=round(x['end']*24);assert a==prev and b>a
 prev=b
 matches=[(k,t)for k,t in timeline.items()if t['first']<=a<t['last']]
 z=dict(index=i+1,scene=x['chapter'],shot=x['shot'],description=x['title'].split(' · ',2)[-1],first=a,stop=b)
 if matches:
  assert len(matches)==1
  k,t=matches[0];applied.add(k);assert b<=t['last']
  z.update(replace=k,manifest=summary['packs'][k],suggestedOffset=a-t['first'],plannedTail=t['duration']*24-(t['last']-t['first']))
  assert z['plannedTail']>=0
 else:
  j=origin[a]
  assert '/renders/' in j['path'] and Path(j['path']).suffix=='.mp4' and round(j['end']*24)==b
  assert initial['sources'][j['path']]==digest(j['path'])
  z.update(keep=j,sha=digest(j['path']))
 edl.append(z)
assert applied==set(timeline) and prev==16960 and len(edl)==232
assert sum('keep'in z for z in edl)==35
hits=[12692+x for x in rd(I/'reeds/audiolog.json')['events']]
assert len(hits)==7 and all(timeline['ep1_s40_g1']['first']<=i<timeline['ep1_s40_g1']['last'] for i in hits)
assert hits[-1]<next(z['first'] for z in edl if z['scene']=='s40'and z['shot']=='st10')
assert not any(z['scene'] in ['s28','s29']for z in edl)
wr(W/'assembly_plan.json',dict(phase='等待用户听审，正式素材回收后必须按动作与口型实际对版',fps=24,frames=prev,source=v['sha256'],sequence=edl,thunderFrames=hits,notes=['核对第一响、贴地双闪与最后一响。最后一击以后才出现施法者。','回忆三个声音来自正片原声，临时整集音轨不入成片。','用长刀格挡、闪避和斩藤，近身动作按受力点对齐。','跟踪两片褐叶、缺口圆台、断柱，六尊只碎各一次，锤断后不再出现。','树桩先给观众，逍遥听见脚步远去才转身，靠近后才确认。','把医嘱、丹瓶交接、收好后再致谢分清楚。']))
print('timeline',prev,'shots',len(edl),'reuse',len(edl)-sum('replace'in z for z in edl),'replacement',sum('replace'in z for z in edl),'thunder',hits)
