from pathlib import Path
z=Path(__file__).resolve().parent
p=z/'stage.py';s=p.read_text('utf-8-sig')
s=s.replace('def mesh(coords',"""for o in s.objects:
 if o.name.startswith('颈'):
  size=.72 if o.parent.parent.name=='少女' else .77
  o.scale=(size,size,size)
def mesh(coords""")
s=s.replace(' s.render.filepath=',(z/'markers.py').read_text('utf-8-sig')+'\n s.render.filepath=')
p.write_text(s,'utf8')
