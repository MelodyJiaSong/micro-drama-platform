"""只读原工程，复测逐个替身部件及随场状态。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,save,D
from cistern import mount
from supports import cast_visible
from retinue import actual
from niche import *
def test(ver,key):
    _,m,s=load(ver,key)
    if 'test' in sys.argv:mount(s,m,key)
    if 'solve' in sys.argv:
        from repose import resolve
        rec=resolve(s,m)
        print(str(rec)[:720],flush=True)
    with cast_visible(s):
        result={}
        for o in s.objects:
            part=o.get('part','')
            if part not in ('blocking.vow','blocking.recline','blocking.pill','vow.bed','vow.silks','pill.pharmacy')and 'reclin'not in part:continue
            if o.type!='MESH':continue
            pts,_,_=actual([o])
            result[o.name]=dict(part=part,pos=list(o.matrix_world.translation),lo=[min(p[i]for p in pts)for i in range(3)],hi=[max(p[i]for p in pts)for i in range(3)],verts=len(pts),coll=o.users_collection[0].name)
        save(D/'reconciliation'/('trial_'+key+'.json'),dict(actors=[p for p in m['rehearsal']if p['area']in ('vow','pill')],objects=result,keys=list(m),cams=[p.name for p in s.objects if p.type=='CAMERA'and ('vow'in p.name or 'pill'in p.name)]))
        print(ver,key,len(result),flush=True)
for ver,key in zip(['north02','dress04','dress02'],['shuiyue','shuiyue_wedding','shuiyue_cut']):test(ver,key)
