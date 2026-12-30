from pathlib import Path
W=Path(__file__).resolve().parent;G=W.parent;B=G.parent
def save(n,t): (W/n).write_text(t,'utf8')
src=(G/'read_geometry.py').read_text('utf8')
src=src.replace('B=W.parent','B=W.parent.parent').replace("[('m38','yuhang'),('m43','yuhang'),('m43','yuhang_after')]","[('m46','yuhang'),('m46','yuhang_after')]").replace("((-16.7,16.9),(-30,7.5),(-.45,13))","((-16.7,22.6),(-44,7.5),(-.65,13))").replace("probe_file('places.py','poses')","probe_file('routes.py','routes')")
save('read46.py',src)
save('risers.py',(G/'risers.py').read_text('utf8'))
cam=(G/'cameratest.py').read_text('utf8').replace("'inn':(3.4,-17.94,0)","'east':(13.69,-16.03,0),'south':(10.95,-26.58,0),'southEnd':(6.41,-39.471,0),'eastEnd':(18.348,-16.03,0),'southTurn':(10.95,-39.471,0),'wellJunction':(9.978,-18.668,0),'inn':(3.4,-17.94,0)")
save('cameratest.py',cam)
for n in ['walk.py','scout690.py','pole.py']:save(n,(B/n).read_text('utf-8-sig').replace('w.parents[2]','w.parents[4]'))

