from outdoors import *
from tideline import Grove,fracture,orchard,coast,records
def visit(N):
 R=N.R
 R.zone('cameras','16 · 两岸与墓道机位');R.group('exterior','勘景 · 林岸与洞天')
 def camera_set(card,where,d,turn=0):
  x,y,z=where
  for name,dx,dy,eye,lens in [('front',0,-1,1.68,29),('reverse',.15,1,1.62,27),('side',1,-.17,1.49,32),('wide',-.85,-1.56,d*.572,21)]:
   a=dx*cos(turn)-dy*sin(turn);b=dx*sin(turn)+dy*cos(turn)
   view(R,card+'_'+name,(x+a*d,y+b*d,eye),(x,y,z),lens)
  view(R,card+'_plan',(x,y,57),(x,y,z),32,d*3.81)
 for k,m,u,v,z,d in [('landing',15,74,28,.12,6),('path',16,117,63,1.2,5),('forest',17,61,16,1.23,5),('willow',17,125,54,.63,3.25),('spark',17,114,48,1.23,4),('lotusmaze',18,89.5,25.5,.19,12),('mazeleaf',18,69,-17,.07,4),('mazestart',18,89.5,46,.78,5),('leafboard',18,55,12,.106,3),('leafride',18,80,12,.139,4.1),('leafturn',18,86,16,.07,3.84),('mazepost',18,52,-4,.21,4),('guardianward',18,78.5,43,1.14,4.8),('mercy',18,38.5,-11,1.32,5.2)]:camera_set(k,place(m,u,v,z),d)
 o=view(R,'island_full',(-24,-83,218),(-24,-83,0),32,292)
 o.rotation_euler.z=pi*.5;R.extra['island_full']['roll']=90
 view(R,'island_route',(48,-290,192),(-18,-73,0),19)
 view(R,'maze_full',(-34,-89,90),(-34,-89,0),32,128)
 view(R,'baths_full',(-19,-48,91),(-19,-48,0),32,123)
 view(R,'bank_path',(14.24,11.34,1.61),(14,28.21,1.43),27)
def extend(R,objects):
 N=Grove(R)
 fracture(R,N,objects)
 orchard(N)
 maze(N,R.state=='shuiyue_after')
 coast(N)
 visit(N)
 R.scene['地理转换']='长桥 17/20 两端接合。S17、18/19、16、15 依出入口中心差沿东西 0.61、南北 0.65 米每格拼合。拼接尺度与岸外山水为拍摄推定。'
 R.scene['使用提示']='16 组勘景机位，island_full 总图、island_route 南北轴、maze_full 水阵、baths_full 桃林。每个地点 front/reverse/side/wide/plan。'