from studio import *
from spirit import *
rd=init(1460,640,1.25)
for k,cam in enumerate([(V(.1,.62,2.55),V(.03,.499,0),31.,3.,2.5,.92),(V(.51,.71,5.36),V(-.14,1.,0),27.,0.,5.,.5)]):
    bg=Batch(rd.bones)
    pa=testpose(.4);pa.pelvis[0]=-6 if k==0 else 0
    tip=pose_man(bg,.4,pa)
    v=[V(.63,.393,-.07,-27,0,7,.3,1.),V(-.63,.487,.03,35,4,-7,1.,.81)] if not k else [V(1.81,.45,0,-62,-16,10,.8,.95),V(-1.98,.975,.11,68,0,-12,1.,.85)]
    for i in [0,1]: move_spirit(rd.bones,i,.7,v[i])
    view=dict(cam=cam,feet=pa.pelvis*V(1,0,1),a=v[0][:3]-Y*.36,b=v[1][:3]-Y*.32,glow=tip,light=V(0.,0.,0.,.28),burst=0.)
    rd.start();rd.draw(view,bg,None,None,1.5)
    frame=rd.pixels()
    Image.fromarray(frame).save(OUT/f'enemy{k}.png')

