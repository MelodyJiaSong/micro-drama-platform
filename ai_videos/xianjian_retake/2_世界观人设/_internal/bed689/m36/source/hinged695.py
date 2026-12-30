"""可动两扇门，门轴在廊侧门枋上，展开后靠外墙。"""
from roomlib import *
from wards691 import fret

def pair(R):
 C=color_set()
 R.group('south','04b 南门 · 贴墙停扇与活动门轴',True)
 for hand,pivot,name in [(1,2.099,'西'),(-1,3.401,'东')]:
  # 1.302 m between pivots, .6455 m leaf. Handles and hinges must clear the jamb at rest.
  o=R.new('开门 · '+name+'扇',None)
  o.location=coords((pivot,-.124,.053))
  o.lock_location=(True,)*3;o.lock_scale=(True,)*3;o.lock_rotation=(True,True,False)
  o.empty_display_type='CIRCLE';o.empty_display_size=.133
  o['门开角']=-172*hand
  o['操作']='选本轴沿 Z 旋转，%d° 贴墙，Alt+R 闭合。'%o['门开角']
  con=o.constraints.new('LIMIT_ROTATION');con.owner_space='LOCAL';con.use_limit_z=True;con.use_transform_limit=True
  con.min_z=radians(min(0,-172*hand));con.max_z=radians(max(0,-172*hand));con.name='门枢转角'
  def part(n,x,y,z,a,b,c,m):
   p=R.box(n,pivot+x*hand,-.088+y,z,a,b,c,m,.002)
   p.parent=o;p.matrix_parent_inverse=Matrix.Translation(-o.location)
   p['由门轴带动']=name
   return p
  part('敞门裙板',.327,0,.46,.592,.051,.801,'红')
  part('门芯',.327,0,.445,.452,.063,.629,'朱')
  for u in (.034,.6185):part('敞门挺',u,0,1.137,.054,.066,2.186,'红')
  for z in (.084,.838,2.19):part('敞门横档',.326,0,z,.564,.071,.073,'红')
  part('敞门纸',.326,0,1.53,.556,.006,1.316,mat('棂纸','E5CC9E',.88,style='paper',glow=.38))
  fret(lambda u,v,a,h:part('门心棂',.326+u,0,1.53+v,a,.043,h,'朱'),.553,1.317)
  part('拉手底',.574,0,.872,.068,.109,.083,C['brass'])
  for h in (.227,1.927):
   R.rod('轴钉',(pivot,-.124,h-.078),(pivot,-.124,h+.079),.012,C['brass'])
   R.box('门合页',pivot-.053*hand,-.119,h,.111,.028,.113,C['brass'])
   part('铜门耳',.043,-.026,h,.079,.023,.071,C['brass'])
   part('铜门耳',.014,-.033,h,.031,.018,.071,C['brass'])
  o.rotation_euler.z=radians(o['门开角'])
 bpy.context.view_layer.update()

