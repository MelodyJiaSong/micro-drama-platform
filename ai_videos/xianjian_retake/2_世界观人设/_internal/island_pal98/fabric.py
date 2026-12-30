"""以小树桩实测轮廓定制缎衣和帛带。两层都测外缘、背面和厚度。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from orchardfinish import *
from mathutils.bvhtree import BVHTree
import numpy as np
def parts(s):
    cloth=sorted(objects(s,'forest.robe'),key=lambda q:'靛'in q.name)
    wood=[o for o in objects(s,'forest.stump') if o.type=='MESH']
    assert len(cloth)==2
    return cloth,surface(wood)

def prove(s,m):
    col=getcol(s,'forest.robe')
    h=col.hide_viewport;col.hide_viewport=False
    bpy.context.view_layer.update()
    try:
        cloth,wood=parts(s)
        report={}
        for i,o in enumerate(cloth):
            shape=surface([o])
            hits=len(wood.overlap(shape))
            vs=[o.matrix_world@v.co for v in o.data.vertices]
            def measure(tree):
                return min(tree.find_nearest(p)[3]for p in vs)
            test=dict(衣木相交=hits,衣木间隙=measure(wood),顶点数=len(vs),最底点=min(p.z for p in vs))
            if i:test.update(衣带相交=len(shape.overlap(base)),衣带间隙=measure(base))
            else:base=shape
            print(o.name,test,flush=True)
            report[o.name]=test
            assert not hits and not test.get('衣带相交')
            assert 0<test['最底点']<.38
            assert 0<test.get('衣带间隙',test['衣木间隙'])<.0017,test
        return report
    finally:
        col.hide_viewport=h;bpy.context.view_layer.update()

def cloth_fit(s,m):
    col=getcol(s,'forest.robe')
    h=col.hide_viewport;col.hide_viewport=False;bpy.context.view_layer.update()
    clothes,wood=parts(s)
    x0,y0,z0,rr=m['实桩'][1]
    for layer,o in enumerate(clothes):
        # 从树心向外取横截面。下摆沿木纹自然垂落，月白衣外侧压一条对折的披帛。
        a,b=(119,321)if not layer else(30,301)
        u,t=np.meshgrid(np.linspace(-1.,1.,a),np.linspace(-1.,1.,b))
        alpha=t*((2.006 if layer else 1.908)+.102*np.sin(2.64*u-layer*1.7)+.076*t+.026*np.cos(13*u+1.2*t))
        x=x0+(-.019+.231*u+.022*np.sin(3.4*t-.9)+.0075*t*t if not layer else .087+.052*u+.025*np.sin(3.4*t-.88)+.008*t*t)
        sy,cz=np.sin(alpha),np.cos(alpha)
        O=np.stack([x,x*0+y0,x*0+.392],2)
        N=np.stack([x*0,sy,cz],2)
        dr=np.zeros_like(u)
        target=wood if layer==0 else base
        for j in range(0 if layer else b):
            for i in range(a):
                ray=N[j,i];p=O[j,i]+.684*ray
                d=target.ray_cast(p,-ray,.635)[3]
                if d is not None:dr[j,i]=.684-d
        # 无透视拉伸的平滑包络。尖端横向过渡，不以低点均值削平表面。
        fall=((1/.32)**7*np.maximum(0,cz)**7+np.abs(sy/.34)**7)**(-1/7)
        dr=np.maximum(dr,fall*(1-.143*(x-x0)**2/.235**2))
        floor=dr.copy()
        for _ in range(39):
            p=np.pad(dr,1,mode='edge')
            mid=.25*(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])
            dr=np.maximum(floor,mid)
        wave=((1+np.sin((4.3 if layer else 13.4)*u+.7*alpha-.36*np.sin(alpha*5+u*3)))**1.514*.0058
              +.0021*(1+np.cos(21*u+4.6*t+.743*np.sin(6*u-3*t)))+.0024*np.exp(-((abs(u)-.95)/.029)**2))
        dr+=wave*(.34+1.81*t*t)
        if layer:
            sl=np.s_[10:-10,71:101]
            O,N,r0=(q[sl] for q in saved)
            dr=r0+.0028+wave*(.23+.52*t*t)
        # 两面封边。沿同一条实测射线抽样，加厚时仍不会侵入支承面。
        grid=np.arange(a*b).reshape(b,a);n=a*b
        Q=np.stack([grid[:-1,:-1],grid[:-1,1:],grid[1:,1:],grid[1:,:-1]],2).reshape(-1,4)
        ring=np.concatenate([grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]])
        nxt=np.roll(ring,-1)
        G=np.vstack((Q[:,::-1],Q+n,np.stack([ring,nxt,nxt+n,ring+n],1)))
        F=np.vstack([G[:,[0,1,2]],G[:,[0,2,3]]]).tolist()
        def mesh(delta):
            r=dr+delta
            return np.concatenate([(O+N*v[:,:,None]).reshape(-1,3)for v in (r,r+(.0028 if not layer else .0021))]).tolist()
        # 极窄的常春藤或树皮凿口可能落在两条射线之间。只抬起这些交点附近的衣褶。
        for step in range(28):
            shape=BVHTree.FromPolygons(mesh(.0028),F)
            pairs=shape.overlap(wood)
            if layer:pairs+=shape.overlap(base)
            if not pairs:break
            fids={i for i,j in pairs}
            mask=np.zeros((b,a))
            for i in fids:
                for j in F[i]:mask.flat[j%n]=.006
            print('修整针脚',layer,step,len(pairs),np.nonzero(mask)[0].min(),np.nonzero(mask)[0].max(),flush=True)
            for _ in range(7):
                p=np.pad(mask,1,mode='edge')
                mask=np.maximum(mask,.76*np.maximum.reduce([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]))
            dr+=mask
        low,high=(-.00006,.006) if layer else (-.009,.012)
        for _ in range(10):
            d=.5*(low+high)
            shape=BVHTree.FromPolygons(mesh(d),F)
            if shape.overlap(wood) or (layer and shape.overlap(base)):low=d
            else:high=d
        print('衣层',layer,low,high,dr.min(),dr.max(),flush=True)
        assert high<.012
        o.modifiers.clear()
        o.matrix_world=Matrix.Identity(4)
        mat=o.active_material
        replace(o,mesh(high+.000225),F,mat,True)
        bpy.context.view_layer.update()
        if not layer:base=surface([o]);saved=(O,N,dr+high+.000225)
    col.hide_viewport=h;bpy.context.view_layer.update()
    m['衣木复验']=True
    m['搭衣量测']=prove(s,m)

def tune(s,m):
    cloth_fit(s,m)
    for o in objects(s,'island.ravine'):
        if title(o)=='溪石与岩层':
            o.location.z-=.011
    bpy.context.view_layer.update()
    camera(s,m,'willow_side',(3.36,-70.58,1.07),(4.588,-69.129,.586),31.4)
    m['溪石调整']='石底下沉 11 毫米，清出山口石径。'
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        if k=='island':
            _,m,s=load(src,k);tune(s,m)
        else:
            _,m,s=load(ver,'island');drape(s,m)
        persist(folder,k,s,m)
