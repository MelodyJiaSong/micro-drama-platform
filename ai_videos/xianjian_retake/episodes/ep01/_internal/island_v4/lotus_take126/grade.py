from units import *
import colorsys,math
def limit(v):return min(1,max(0,v))
def smooth(v):
 v=limit(v)
 return v*v*(3-2*v)
def map_color(r,g,b):
 h,s,v=colorsys.rgb_to_hsv(r,g,b);h*=360
 w=smooth((h-53)/16)*smooth((149-h)/28)*smooth((s-.11)/.32)
 h+=w*(134-h)*.79
 v*=1-.375*w
 s*=1-.238*w
 r,g,b=colorsys.hsv_to_rgb(h/360,s,v)
 def shape(x):return limit(x-.07*math.sin(min(1,x*1.14)*math.pi))
 return shape(r*.96),shape(g*.985),shape(b*1.02)
lut=W/'jade.cube';size=33
with lut.open('w')as f:
 f.write('LUT_3D_SIZE 33\n')
 for b in range(size):
  for g in range(size):
   for r in range(size):
    f.write('%.6f %.6f %.6f\n'%map_color(r/32,g/32,b/32))
cfg={'M004':'lut3d='+lut.as_posix(),'M005':'lut3d='+lut.as_posix()}
write(W/'color.json',cfg)
write(W/'trims.json',dict(M004=[2,52],M005=[0,58]))
print(status()['states'])
