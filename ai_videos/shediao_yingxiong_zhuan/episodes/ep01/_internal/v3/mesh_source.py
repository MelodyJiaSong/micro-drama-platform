from anatomy_src import *
import zipfile
try:
 m=request(src,'0-49674479','base.zip')
 assert m['length']==49674480
 z=zipfile.ZipFile(base/'base.zip')
except Exception as e:
 print('full',str(e)[:173],flush=True)
 def part(start):
  t='bytes_%09d.bin'%start;end=min(start+1024*1024,49674480)-1
  m=request(src,str(start)+'-'+str(end),t)
  assert m['range']==f'bytes {start}-{end}/49674480',m
  return base/t
 with cf.ThreadPoolExecutor(3)as pool:pp=list(pool.map(part,range(0,49674480,1024*1024)))
 with (base/'cc0.zip').open('wb')as f:
  for p in pp:f.write(p.read_bytes())
 z=zipfile.ZipFile(base/'cc0.zip')
assert z.testzip()==None
p=base/'human_base_meshes_bundle.blend';p.write_bytes(z.read(p.name))
dump(base/'mesh.json',dict(source=src,bundle_sha=sha(Path(z.filename)),content_sha=sha(p),asset='Blender Studio Human Base Meshes v1.2.0',purpose='仅用头、眼、手的几何网格。禁用自动脚本，不安装资源库。'))
print(p.name,sha(p),p.stat().st_size)