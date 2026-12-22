"""Regenerate the approved move with neutral arm guides. No footage or arm meshes are imported from a live take."""
from pathlib import Path
import re
h=Path(__file__).resolve().parent; orig=h.parent/'motion_abyss'
s=(orig/'motion.py').read_text('utf8')
s=s.replace(" k=group+'/'+str(n)",""" # Exclude the same decoration layers as the second recorded pass.
 if str(n).startswith(('skirt','train','mane','ribbon1','ribbon2','branch','mistPine','treeStem','crack','fracture')):return
 k=group+'/'+str(n)""")
s=re.sub("revolve\\('bracer',.*","",s)
s=s[:s.index('def fingers(')]+'''# Position only. One featureless sphere, no rotating transform or moving fingers.
revolve('ball',[(sin(a),cos(a),cos(a)) for a in np.linspace(-pi/2+.0001,pi/2-.0001,33)],48)
revolve('limb',[(-.5,.99,.99),(-.45,1.,1.),(.46,1.,1.),(.5,.99,.99)],28)
prev_pole={}
def neutral(fn,side,a,target,pole,foe=False):
 # A fixed elbow-to-sphere span includes the distance from wrist to palm centre.
 L,H,arm_rad,r,colour=(.440,.414,.079,.105,(.196,.421,.344)) if foe else (.302,.333,.050,.069,clay)
 delta=target-a
 axis0=norm(delta)
 dist=clamp(delta.length,.163,L+H-.00065)
 point=a+axis0*dist
 # Transport the elbow plane and limit orientation flips at extension.
 def planar(vec):return vec-axis0*vec.dot(axis0)
 bend=norm(planar(pole))
 last=prev_pole.get((foe,side))
 if last is not None:
  old=norm(planar(last))
  if old.length>.9:
   theta=atan2(axis0.dot(old.cross(bend)),old.dot(bend))
   bend=Q(axis0,clamp(theta,-.50,.50))@old
 if bend.length<.9:bend=norm(planar(Y))
 prev_pole[foe,side]=bend
 along=(dist*dist+L*L-H*H)/(2*dist)
 e=a+axis0*along+bend*sqrt(max(0,L*L-along*along))
 tag=('dark' if foe else 'light')+str(side)
 upper=ghost if foe else clay
 up_r=.127 if foe else .076
 link(fn,'upper_'+tag,a,e,up_r,upper,'limb')
 fn('elbow_'+tag,'ball',upper,e,I,(up_r,)*3)
 link(fn,'span_'+tag,e,point,arm_rad,upper,'limb')
 fn('ball_'+tag,'ball',colour,point,I,(r,)*3)
 return point

'''+s[s.index('def hero('):]
s=s[:s.index('  elbow=two(shoulder,wrist')]+'''  target=wrist+norm(dir)*.049
  pole=R@xyz(-.51,.65*i,-1.)
  if t>=T:
   u=t-T
   # Move with the falling torso; lock the supporting sphere only on contact.
   reach=p+R@xyz(.012+.164*i+.05*sin(t*2.58),i*.699,.34+.135*sin(t*2.58)*i+.13*bank(T)*i)+R@norm(xyz(.1,i,-.119))*.049
   drop=shoulder+norm(xyz(.51,i*.29,-1.0))*.621
   aim=lerp(reach,drop,smooth(.00,.29,u))
   anchor=xyz(cross.x+(2.905 if i==-1 else 2.811),cross.y+(-1.108 if i==-1 else -.456),ground+(.066 if i==-1 else .151))
   aim=lerp(aim,anchor,smooth(.30,.58,u))
   target=lerp(aim,target,smooth(.795,1.18,u))
   pole=lerp(pole,xyz(-.74,i*.92,.34),pulse(u,.18,.49,.86,1.26))
  neutral(fn,i,shoulder,target,pole)
  ell(fn,'cap'+sign,shoulder,(.091,.084,.086),clay,R)
'''+s[s.index('  # long split tails'):]
s=s[:s.index('  elbow=two(shoulder,palm')]+'''  neutral(fn,s,shoulder,palm+norm(d)*.049,xyz(-.3,s,-.6),True)
'''+s[s.index('  for i in range(5):',s.index('  elbow=two(shoulder,palm')):]
s=s.replace("'03_Matron/witchHand'+('1' if n==0 else '-1')+'palm'","'03_Matron/ball_dark'+('1' if n==0 else '-1')")
assert all(x not in s for x in ['bracer','digit','nail','thumb','fingers(','witchHand'])
s=s.replace("scene['notes']='24fps | A 1–468 | B 469–827 | continuity study, no generation approval'","scene['notes']='Hand guides | 24fps | A 1–468 | B 469–827 | fixed-length arms, sphere centres only | pending director review'")
(h/'motion.py').write_text(s,'utf8')
# Same projection and light as the material-corrected pass. The removed decorations are absent from the .blend itself.
play=(orig.parent/'flight_real/proxy_pass.py').read_text('utf8')
a=play.index('code=code.replace("ctx=gl.create"')
b=play.index('code=code.replace("float sh=',a)
play=play[:a]+play[b:]
play=play.replace("w=t.parent/'motion_abyss'","w=t").replace("code=(w/'play.py').read_text('utf8')","code=(w.parent/'motion_abyss/play.py').read_text('utf8').replace(\"base/'_internal/runtime'\",\"base.parent/'motion_abyss/_internal/runtime'\")")
(h/'render.py').write_text(play,'utf8')
print('prepared',h)
