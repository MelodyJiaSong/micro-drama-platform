"""同一组建筑四种陈设，均取已存证的封存版本扩建。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,save,D
from niche import *
from bronzework import burner,hall_finish
from supports import touch
from retinue import resting
from cistern import mount
from repose import resolve

def axes(s,m):
    def setat(stems,eye,tgt,mm):
        for stem in stems:
            if s.objects.get(stem):cam(s,m,stem,eye,tgt,mm)
    setat(['palacereverse','palacereverse_front'],(-1.12,19.12,1.92),(-8.28,14.86,1.64),20)
    setat(['palace_reverse','after_palace_reverse'],(-9.25,15.40,2.09),(2.2,15.4,.15),14.43)
    setat(['palaceincense_side'],(-4.308,12.816,.883),(-4.84,15.40,.421),23.7)
    bpy.context.view_layer.update()
def assemble(v,ver,k):
    dst=D/ver
    dst.mkdir(exist_ok=True)
    if (dst/(k+'.blend')).exists():raise FileExistsError(k)
    _,m,s=load(v,k)
    after=k=='shuiyue_after'
    print('源工程',v,k,m['project'],flush=True)
    sculpture(s,m)
    hall_finish(s,m,after)
    burner(s,m)
    chest(s,m,after)
    axes(s,m)
    mount(s,m,k)
    m['关节着地']={area:touch(s,m,area) for area in ['palace','hallway']}
    if after:m['遇袭实测']=resting(s,m)
    record=resolve(s,m)
    save(D/'reconciliation'/(ver+'_'+k+'_adjust.json'),record)
    assert not record['issues'],record['issues']
    print('机位遮挡',[(a,b)for a,states in record['framing'].items()for b,r in states.items()if r['others']or not r['inside']],flush=True)
    print('机位表',len(m['cameras']),len(m['造像细节']),flush=True)
    m['内殿版本']=ver
    persist(dst,k,s,m)

if __name__=='__main__':
    original,version,*names=sys.argv[sys.argv.index('--')+1:]
    for name in names:assemble(original,version,name)
