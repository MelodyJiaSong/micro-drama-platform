from code import *
d=Path(__file__).resolve().parents[4]/'2_世界观人设/_internal/stages'
edit(d/'detail.py',('if not m.use_nodes:texture(m)',"if base not in ('shuiyue','yuhang') or not m.use_nodes:texture(m)"),('if n in (\'岩壁\',\'岩柱\'):',"if n in ('岩壁','岩柱') and h<10:"),("w*.42*cos(a);v=y+d*.43*sin(a)","w*.32*cos(a);v=y+d*.32*sin(a)"),("if n in ('树冠','灌木','花丛'):","""if n in ('立像','头冠','岩壁','树冠','灌木','花丛','荷叶','莲花','渡叶','莲叶'):
   for face in o.data.polygons:face.use_smooth=True
   m=o.modifiers.new('有机体面','SUBSURF');m.levels=1;m.render_levels=2
   if n in ('树冠','岩壁','灌木'):
    tex=bpy.data.textures.new('风化','CLOUDS');tex.noise_scale=.45
    m=o.modifiers.new('自然轮廓','DISPLACE');m.texture=tex;m.strength=min(w,h)*.27
  if n in ('树冠','灌木','花丛'):"""),("if n=='莲花':","""if n=='立像':
   for i in (-1,1):
    rod('汉白',(x+i*.29,y,z+.64),(x+i*.39,y-.11,z+.15),.145,.18,16)
    rod('汉白',(x+i*.39,y-.11,z+.15),(x+i*.055,y-.37,z+.45),.18,.065,16)
    for j in range(8):
     rod('汉白',(x+i*.032*j,y-.28,z+.22),(x+i*(.032*j+.13),y-.3,z-1.14),.047,.059)
    for j in range(9):petal('铜金',x,y,z+1.685,j*.7,.24,.25,.07)
  if n=='莲花':"""))
edit(d/'views04.py',('if dest.exists():continue','if dest.exists() and dest.stat().st_mtime>(folder/(tag+".blend")).stat().st_mtime:continue'))



