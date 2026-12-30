"""两对格窗使用独立木扇，外侧销轴允许向外打开。与暗板一样，操控器属于主工程。"""
from roomlib import *
leaves=['床尾 · 西扇','床尾 · 东扇','案前 · 西扇','案前 · 东扇']
def casements(R):
 C=color_set()
 R.group('north','03b 四扇活窗 · 选轴转 Z',True)
 B=R.box
 for q,s in enumerate(BEDROOM_WINDOWS):
  for j in (0,1):
   l=s+j*.88
   outer=l+(.018 if not j else .862)
   sign=1-2*j
   handle=R.new('开窗 · '+leaves[q*2+j],None)
   handle.location=coords((outer,6.5715,1.6245))
   handle.empty_display_type='CIRCLE';handle.empty_display_size=.093
   handle.lock_location=(True,True,True);handle.lock_scale=(True,True,True);handle.lock_rotation=(True,True,False)
   handle['用途']=f"外推此窗，沿 Z 旋转 {sign*78}°。Alt+R 合上。"
   handle['外推角']=sign*78
   hinge=handle.constraints.new('LIMIT_ROTATION')
   hinge.owner_space='LOCAL';hinge.use_limit_z=True;hinge.use_transform_limit=True
   hinge.min_z=radians(min(0,sign*84));hinge.max_z=radians(max(0,sign*84))
   hinge.name='窗扇限位'
   def attach(piece):
    piece.parent=handle;piece.matrix_parent_inverse=Matrix.Translation(-handle.location)
    return piece
   def box(*args):return attach(B(*args))
   for x in [l+.04,l+.84]:box('窗扇边框',x,6.49,1.6245,.05,.067,1.357,'红',.003)
   for z in [.973,2.276]:box('窗横档',l+.44,6.490,z,.750,.067,.054,'红',.003)
   # One continuous centre cross with mirrored cloud-return brackets on both faces.
   def stick(a,b,c,d):
    x=l+.44+(a+c)*.1875;z=1.6245+(b+d)*.3123
    return box('拐子棂',x,6.49,z,abs(a-c)*.375+.016,.032,abs(b-d)*.6246+.016,'红',.0015)
   anchor=stick(-1,0,1,0);stick(0,-1,0,1)
   if not j:R.pin('床脚窗'if not q else '书案窗',anchor)
   for dx in (-1,1):
    for dz in (-1,1):
     for line in [[(0,.105),(.48,.105),(.48,.29),(.72,.29),(.72,.68),(.49,.68),(.49,.53),(0,.53)],
                  [(1,.25),(.784,.25),(.784,.06),(.608,.06),(.608,0)],
                  
                  
                  [(1,.45),(.86,.45),(.86,.31),(.72,.31)],
                  [(1,.61),(.72,.61)],[(.72,.50),(.59,.50),(.59,.29),(.48,.29)],
                  [(1,.81),(.752,.81),(.752,.93),(.55,.93),(.55,1)],
                  [(.91,1),(.91,.71),(.72,.71),(.72,.68)],
                  [(.49,.68),(.49,.85),(.18,.85),(.18,.955),(0,.955)],
                  [(.28,.85),(.28,.73),(0,.73)],[(.49,.85),(.61,.85),(.61,.93)]]:
      for a,b in zip(line,line[1:]):stick(dx*a[0],dz*a[1],dx*b[0],dz*b[1])
   for z in (1.098,2.138):
    B('窗枢承托',outer-sign*.016,6.566,z,.05,.025,.072,'柜',.001)
    B('固定合页',outer-sign*.048,6.578,z,.087,.006,.068,C['brass'],.001)
    attach(R.rod('窗销',(outer,6.5715,z-.053),(outer,6.5715,z+.053),.006,C['brass']))
    box('铜折页',outer+sign*.026,6.549,z,.041,.057,.051,C['brass'],.0012)
    box('窗扣',outer+sign*.035,6.455,z,.032,.009,.066,C['brass'],.001)
   box('窗拉手',l+.44+sign*.398,6.446,1.6245,.022,.027,.047,C['brass'],.002)
def pose(scene,which=None,angle=78):
 for ob in scene.objects:
  if '外推角'not in ob:continue
  ob.rotation_euler.z=radians(math.copysign(angle,ob['外推角'])) if which and which in ob.name else 0
 bpy.context.view_layer.update()
