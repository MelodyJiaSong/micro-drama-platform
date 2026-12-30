import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from shoals import *
v,k=sys.argv[sys.argv.index('--')+1:];_,m,s=load(v,k)
records={}
for ob in s.objects:
    if ob.type!='MESH' or ob.hide_render:continue
    a=list(zip(*world(ob)))
    x,y,z=[min(r)for r in a];X,Y,Z=[max(r)for r in a]
    if Y<-159 or y>-108 or X<-88 or x>-17 or Z<-.402:continue
    tag=ob.get('part','')
    if tag.startswith(('blocking.','maze.')):continue
    records[ob.name]=dict(tag=tag,lo=[round(i,2)for i in [x,y,z]],hi=[round(i,2)for i in [X,Y,Z]],mats=[a.material.name for a in ob.material_slots if a.material])
save(D/'reconciliation'/v/('south_'+k+'.json'),records)
print('南面对象',Counter((q['tag'],n.split('.')[0])for n,q in records.items()).most_common(23),flush=True)
