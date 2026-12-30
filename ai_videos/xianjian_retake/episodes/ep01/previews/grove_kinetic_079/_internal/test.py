from paint import *
bones=Bones()
start=clock.time()
bg=Batch(bones)
if 'env' in sys.argv:
    from grove import build_forest
    build_forest(bg)
else:
    bg.ell((0,-.4,0),(10,.4,10),'99bc8a',GROUND)
p=Batch(bones)
p.use('body')
p.ell((0,1,0),(.41,.85,.28),'ca6052',ROBE)
print('loads',bg.count,p.count,clock.time()-start)
r=Render(1280,576,bones,bg,p,1.0)
for i in range(2):
    cam=(V(1,1.2,5),V(0,1.04,0),31.,0.,5.,.64)
    view=dict(cam=cam,feet=O,a=X*5.,b=-X*5.,glow=V(2,1,0),light=V(0.,0.,0.,0.),burst=0.)
    r.start();r.draw(view,None,None,None,1.5)
    frame=r.pixels()
    print(i,clock.time()-start)
Image.fromarray(frame).save(OUT/'test.png')

