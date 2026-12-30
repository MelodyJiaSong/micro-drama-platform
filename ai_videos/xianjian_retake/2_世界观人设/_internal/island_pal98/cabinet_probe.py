"""在独立、未保存的内存副本上核实柜、支撑和相关物件。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,save,D
from niche import *
from supports import cast_visible,touch
from collections import Counter
_,m,s=load('north02','shuiyue_after')
with cast_visible(s):
    probes=[]
    for o in s.objects:
        if o.name.startswith(('松青替身 1','北侧','脚踝','膝下','杖断段','边帷','卧灯','断烛','落叶','莲花'))or o.get('part','').startswith(('aftermath.','blocking.vow','clearwell.water','clearwell.pool','vow.mat','palace.table','palace.wicks','palace.pot','pill.pharmacy','palace.damage'))or o.type=='LIGHT':
            d={'n':o.name,'p':o.get('part',''),'type':o.type,'pos':list(o.location),'box':bounds([o]),'hidden':[o.hide_viewport,o.hide_render],'col':[c.name for c in o.users_collection],'mats':[slot.material.name if slot.material else None for slot in o.material_slots]}
            if o.type=='LIGHT':d['light']=[o.data.type,o.data.energy,list(o.data.color)]
            probes.append(d)
    save(D/'reconciliation/north02/props_after.json',probes)
    print('伏卧和北墙',Counter((q['p'],str(q['col']))for q in probes if q['n'].startswith(('松青替身 1','北侧','杖断段','膝下'))),flush=True)
print('开始木匣',flush=True)
data=chest(s,m,True)
print('承托',flush=True)
for area in ['palace','hallway']:touch(s,m,area)
sculpture(s,m)
save(D/'reconciliation/north02/sample_prop.json',{'faces':m['造像细节'],'relic':data})
