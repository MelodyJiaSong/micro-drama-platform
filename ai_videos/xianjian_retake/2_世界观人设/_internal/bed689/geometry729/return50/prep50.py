from pathlib import Path
W=Path(__file__).resolve().parent
P=W.parent/'return46'
def get(n):return (P/n).read_text('utf8')
def save(n,s):(W/n).write_text(s,'utf8')
s=get('read46.py').replace("('m46',","('m50',").replace("(-16.7,22.6),(-44,7.5),(-.65,13)","(-22.7,32.2),(-57,7.8),(-.65,15)")
s=s.replace('if name.type==\'EMPTY\'',"""if name.type=='EMPTY'""").replace("bool(i.packed_file)","hashlib.sha256(i.packed_file.data).hexdigest() if i.packed_file else None")
s=s.replace('def main():',"""class Layers:
 def __init__(self):self.bvhs=[]
 def add(self,verts,faces,offset):
  if faces:self.bvhs.append((BVHTree.FromPolygons(verts,faces,all_triangles=True),offset))
  verts.clear();faces.clear()
 def ray_cast(self,x,v,lim):
  best=(None,None,None,None)
  for t,i in self.bvhs:
   p,n,k,d=t.ray_cast(x,v,lim)
   if k is not None and (best[2] is None or d<lim):best=(p,n,k+i,d);lim=d
  return best
 def find_nearest(self,x,lim):
  best=(None,None,None,None)
  for t,i in self.bvhs:
   p,n,k,d=t.find_nearest(x,lim)
   if k is not None and (best[2] is None or d<lim):best=(p,n,k+i,d);lim=d
  return best
 def touches(self,shape):
  for t,i in self.bvhs:
   for face,k in shape.overlap(t):yield face,k+i
def main():""")
s=s.replace('counter=0','counter=0;stack=Layers();nverts=0')
s=s.replace('     off=len(verts)','     nverts+=n\n     off=len(verts)').replace('     names.extend([obj.name]*t)','     names.extend([obj.name]*t)\n     if len(faces)>450000:stack.add(verts,faces,len(names)-len(faces))')
s=s.replace("print('INDEX',tag,len(verts),len(faces),flush=True)","print('INDEX',tag,nverts,len(names),flush=True)\n  stack.add(verts,faces,len(names)-len(faces))").replace('return BVHTree.FromPolygons(verts,faces,all_triangles=True),names,sigmap','return stack,names,sigmap')
s=s.replace('in shape.overlap(tree)','in tree.touches(shape)').replace("'tree':tree,","'tree':tree,'sigs':sigs,'dep':dep,")
s=s.replace(" probe_file('routes.py','routes')"," probe_file('routes.py','routes')\n probe_file('facilities.py','facilities')")
s=s.replace('def read(rev,key):','def read(rev,key):')
save('read50.py',s)
save('risers.py',get('risers.py').replace("('inn',3.4","('kitchenWest',-12.628,-8.55,0,'X',.119),('kitchenTurn',-13.53,-6.501,0,'Y',.17),('inn',3.4"))
save('cameratest.py',get('cameratest.py').replace("for u in range(1,10):","for u in range(1,18):").replace("for v in range(1,6):","for v in range(1,10):").replace('*u/10','*u/18').replace('*v/6','*v/10').replace("'east':(13.","'cook':(-8.65,-3.12,0),'backKitchen':(-13.534,-4.2,0),'cookDoor':(-10.501,-8.55,0),'wellReverse':(7.93,-19.52,0),'outerTree':(-11.77,-14.36,0),'east':(13."))
save('routes.py',get('routes.py').replace('m46','m50').replace(" 'south':"," 'westKitchen':[(-5.12,-8.55),(-7.684,-8.55),(-10.501,-8.55),(-13.534,-8.55),(-13.534,-5.311),(-13.534,-4.25),(-13.534,-2.02),(-13.239,-1.624),(-13.239,-1.0),(-13.239,.18)],\n 'cook':[(-10.501,-8.55),(-10.501,-7.6),(-10.501,-6.53),(-10.501,-3.09),(-10.42,-2.719),(-8.03,-2.719)],\n 'south':").replace('dist/.089','dist/.072').replace("a+(r+.5)*pi/18","a+(r+.27)*pi/18"))

