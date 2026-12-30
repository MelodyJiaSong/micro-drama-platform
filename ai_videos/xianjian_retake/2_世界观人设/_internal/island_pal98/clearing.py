"""沿实测墓道把侵入净空的树干曲线向林内弯回，保留根、树冠、墓位和通道原样。"""
import sys,os,math
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from levels import *
from mathutils import Vector as V

def correct(s,m):
    tree=s.objects['树干.012']
    evidence=m['memorialDetails']
    assert min(abs(tree.location.x+10.48),abs(tree.location.y-42.83))<.03
    assert len(tree.data.vertices)>=49*32
    offset=tree.matrix_world.to_3x3().inverted()@V((-.012,.046,0))
    # displacement is zero at base and at all branch tips
    for p in tree.data.vertices:
        z=(tree.matrix_world@p.co).z
        a=min(1,max(0,(z+.145)/.52),max(0,(2.235-z)/.53))
        p.co+=offset*a*a*(3-2*a)
    tree.data.update()
    evidence['barkRecess']=dict(tree=tree.name,range_m=[-.145,2.235],peak_m=[-.012,.046,0],
        reason='回访首轮在 (-10.285,42.479) 轴线离树皮 198.7 毫米，腰部余量不足，树干改为向林内缓弯。')
    for name in ('mounds_plan','mounds_plan.001'):
        cam=s.objects.get(name)
        if cam is None:continue
        cam.location=(-5.7,38.67,64);cam.rotation_euler=(0,0,0)
        cam.data.type='ORTHO';cam.data.ortho_scale=18.18;cam.data.clip_start=62.3
        m['cameras'][name]=dict(camera=name,eye=list(cam.location),target=[-5.7,38.67,0],near=62.3,lens=cam.data.lens,span=18.18,ratio=.5625)
    bpy.context.view_layer.update()
def toe(s,m):
    # The second contact is with a buttress root, 72 mm below the shin axis.
    # Draw just the protruding southeast root back to the parent bole.
    tree=s.objects['树干.036']
    assert abs(tree.location.x-5.978)<.01 and abs(tree.location.y-39.176)<.01
    assert len(tree.data.vertices)==49*32+5*63
    tolocal=tree.matrix_world.inverted()
    moved=0
    for p in tree.data.vertices:
        a=tree.matrix_world@p.co
        u=(a.x-5.978)*.81-(a.y-39.176)*.586
        f=max(0,min(1,(u-.046)/.148))
        g=max(0,min(1,(.45-a.z)/.30))
        amount=f*f*(3-2*f)*g*g*(3-2*g)
        if amount>0:
            p.co=tolocal@(a+V((-.049,.035,-.012))*amount)
            moved+=1
    assert moved>14
    tree.data.update()
    m['memorialDetails']['rootRecess']=dict(tree=tree.name,vertices=moved,peak_m=[-.049,.035,-.012],
        reason='东侧石子路 (6.185,38.975) ，距板根最近点 120 毫米，东南板根沿弯曲方向向树基收回。')
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,v,*keys=sys.argv[sys.argv.index('--')+1:]
    path=D/v;path.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        if 'barkRecess' not in m['memorialDetails']:correct(s,m)
        if 'rootRecess' not in m['memorialDetails']:toe(s,m)
        persist(path,k,s,m)
