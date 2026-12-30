"""保留原滩石，移开占据实走区的装饰石，仅在贴水的临岸非行走区用碎砾收边。"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(__file__))
from afterrain import *
import grid18
from ecology import place
def safe(s,m):
    inv=[o for o in objects(s,'island.pebble') if o.name.startswith('岸边碎石 · 登埠')]
    assert inv
    remove(inv)
    pts=np.asarray([place(15,u,v)[:2]for k in ('coast','coast22')for u,v in grid18.evidence(k)['seen']])
    assert len(pts)>200
    art=mats();random.seed(311147)
    g=Earth(None);u=random.uniform;done=0
    for q in range(1648):
        x=u(-42.83,-25.24);y=u(-208.23,-206.19)
        if -35.34<x<-30.023:continue
        sz=u(.021,.245)
        if np.min((pts[:,0]-x)**2+(pts[:,1]-y)**2)<(.69+1.42*sz)**2:continue
        g.rock(random.choice(art['rock']),(x,y,-.086),(sz*.785,sz,sz*.633),15,9,.216)
        done+=1
    unpack(g,getcol(s,'island.pebble'),'island.pebble','海脚潮石')
    m['岸边复位']=dict(tested=len(pts),seaward=done,batches=len(inv))
    bpy.context.view_layer.update()
    print('潮石',m['岸边复位'],flush=True)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k);safe(s,m)
        persist(folder,k,s,m)
