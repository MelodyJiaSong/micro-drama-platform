import argparse,gc
from grove import build_forest
from motion import *
from paint import *
import hashlib
def envbatch(bones):
    bg=Batch(bones)
    key=hashlib.md5(((HERE/'geo.py').read_bytes()+(HERE/'grove.py').read_bytes())).hexdigest()[:8]
    path=OUT/('bg_'+key+'.npz')
    if path.exists():
        with np.load(path) as saved:
            bg.v.append(saved['v']);bg.inds.append(saved['i']);bg.count=len(bg.v[0])
    else:
        build_forest(bg)
        v,i=bg.export()
        np.savez(path,v=v,i=i)
    return bg

def init(w=1280,h=576,ss=1.,shadow=3072,mode='duel'):
    bones=Bones()
    env=envbatch(bones)
    cast=Batch(bones)
    build_man(cast)
    if mode!='solo':
        from spirit import build_spirits
        build_spirits(cast)
    print('vertices',env.count,cast.count)
    rd=Render(w,h,bones,env,cast,ss,shadow)
    del env,cast;gc.collect()
    return rd
def photo():
    rd=init(1420,640,1.34,3072,'solo')
    for k,cam in enumerate([(V(1,1.11,4.91),V(0.,1.0,0),27.,0.,5.,.87),(V(1.74,1.56,2.2),V(.044,1.524,0.),13.,0.,2.57,.63),(V(2.71,.79,3.2),V(0.,1.0,0),32.,0.,4.15,.4)]):
        bg=Batch(rd.bones)
        tip=pose_man(bg,1.,testpose(1.))
        view=dict(cam=cam,feet=O,a=X*5.,b=-X*5.,glow=tip,light=V(0.,0.,0.,.28),burst=0.)
        rd.start();rd.draw(view,bg,None,None,1.5)
        frame=rd.pixels()
        Image.fromarray(frame).save(OUT/f'man{k}.png')
if __name__=='__main__':photo()

