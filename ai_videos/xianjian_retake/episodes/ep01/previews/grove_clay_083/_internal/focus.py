from stage import *
from analyze import periods
from vines import vine_path
def check(hz=60):
    from scipy.spatial.distance import cdist
    items=[];b=Bones();blade_hits=[];whips=[]
    for t in np.arange(0,END,1./hz):
        p=pose(t)
        blade=rig(b,p)
        a,c=actors(t)
        q=boss(t)
        m=keeper_rig(b,t,q)
        cam,tar,f=camera(t)
        mat=perspective(f,2.)@look(cam,tar)
        def proj(p):
            q=mat@np.append(p,1.)
            return q[:2]/q[3]
        head=pt(b['head'],[0,.218,0])
        footA=pt(b['foot1'],[0,.018,.132])
        footB=pt(b['foot-1'],[0,.019,.136])
        grip=pt(blade)
        edge=pt(blade,[0,TIP,0])
        s=np.linspace(grip,edge,30)[5:]
        pad=.087
        obs=[head,footA,footB,pt(b['knee-1']),pt(b['knee1']),grip,pt(b['elbow1']),pt(b['palm1'])]
        h=abs(np.asarray([proj(point) for point in obs]))
        v=proj(edge)
        large=q[:3]
        kc=abs(proj(large)) if 19.248<t<41.4 else O[:2]
        fa=abs(proj(a[:3])) if t<11.345 else O[:2]
        fc=abs(proj(c[:3])) if t<18.401 else O[:2]
        items.append((h[:,0].max(),h[:,1].max(),abs(v[0]),v[1],-v[1],fa[0],fa[1],fc[0],fc[1],kc[0],kc[1]))
        blade_hits.append([min(np.linalg.norm(s-j,axis=-1)) for j in (a[:3],c[:3],large)])
        if 20.6<t<26.5 or 38.6<t<40.3:
            vine=vine_path(t,m,q)
            body=[pt(b['head'],[.0,.121,0]),pt(b['back'],[0,.324,0]),p.pelvis]+obs[1:5]
            whips.append((cdist(vine,body).min(),cdist(vine,s).min()))
        else:whips.append((9.,9.))
    for i,n in enumerate(['actorX','actorY','tipX','tipTop','tipLow','leftX','leftY','rightX','rightY','bossX','bossY']):
        v=np.asarray(items)[:,i]
        print(n,round(max(v),2),periods(v,(.926,.941,.934,.935,.935,.889,.772,.889,.772,.779,.475)[i],hz,7))
    for i,n in enumerate(['round','sharp','boss']):
        v=np.asarray(blade_hits)[:,i]
        print('contact',n,periods(-v,(-.352,-.377,-.796)[i],hz,12))
    for i,n in enumerate(['body','edge']):
        print('lash',n,periods(-np.array(whips)[:,i],-.199 if not i else -.085,hz,8))
if __name__=='__main__':check()
