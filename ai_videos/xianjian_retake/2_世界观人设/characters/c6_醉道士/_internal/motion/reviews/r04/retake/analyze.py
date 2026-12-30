from evidence import *
import math
def rows(p,sep=','):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=sep))
d={};total=0;issues=[]
for p in sorted((x/'edit8').glob('*/independent.csv')):
 k=p.parent.name
 if not (p.parent/'preflight.tsv').exists():continue
 tr=rows(p);total+=len(tr)
 g=rows(p.parent/'stage.csv');results=rows(p.parent/'preflight.tsv','\t')
 if not results:continue
 req=('zero','outside','gazeArms','other','feet')
 eq=('settings','pose','angle','frameBack','preVideoLayers','recompute')
 extras={z:[int(u['frame']) for u in tr if u[z]!='True'] for z in req}
 errors={z:[int(u['frame']) for u in results if u[z]!='True'] for z in eq}
 stageErr=[]
 for z in g:
  mode=z['mode'];dr=float(z['dr']);dl=float(z['dl']);gaze=float(z['lookAngle'])
  anomalous=(mode not in ['right','half'] and dr!=0 or mode!='left' and dl!=0 or max(dr,dl)>.0591 or mode=='half' and dr>.02957 or mode=='gaze' and gaze<1)
  if anomalous:stageErr.append([z['frame'],mode,dr,dl,gaze])
 def span(field):return [min(float(u[field]) for u in tr),max(float(u[field]) for u in tr)]
 stats={z:span(z) for z in ('dr','dl','hr','hl','gazeAngle','armError','deltaError')}
 status=max(stats['dr'][1],stats['dl'][1])<=.0591 and max(stats['hr'][1],stats['hl'][1])<=.02957 and stats['gazeAngle'][0]>1 and stats['armError'][1]<.002 and stats['deltaError'][1]<.0001
 trace=all(u['status']=='ok' and int(u['rows'])==len(tr) for u in results)
 good=all(not v for v in [*extras.values(),*errors.values(),stageErr]) and status and trace
 if not good:issues.append(k)
 d[k]={'frames':len(tr),'flags':extras,'errors':errors,'stats':stats,'stageErr':stageErr,'stageCount':len(g),'preflight':results,'good':good,'independent_sha':sha(p),'stage_sha':sha(p.parent/'stage.csv'),'preflight_sha':sha(p.parent/'preflight.tsv')}
 print(k,len(tr),len(g),len(results),good,stats['gazeAngle'],stats['armError'],stats['deltaError'],results[0]['speedAfter'],results[0]['loopAfter'])
 if not good:print(k,str(d[k])[:760])
 if k in ('k6002','k6003','k6004'):
  for z in g:
   if int(z['frame']) not in {'k6002':(61,82,214),'k6003':(250,),'k6004':(288,)}[k]:continue
   print(k,z['frame'],z['mode'],z['rY'],z['lY'],z['dr'],z['dl'],z['lookAngle'])
print('cases',len(d),'frames',total,'stage',sum(v['stageCount'] for v in d.values()),'preflight',sum(len(v['preflight']) for v in d.values()),'issues',issues)
if len(d)==21:
 put(x/'edited.json',d)
 print('edited.json',sha(x/'edited.json'))
