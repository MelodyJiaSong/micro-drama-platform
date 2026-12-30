from pathlib import Path
import bpy, numpy as np, json
v=Path(__file__).resolve().parent
def vec(q):return [round(float(a),5)for a in q]
with bpy.data.libraries.load(str(v/'source/human_base_meshes_bundle.blend'),link=False)as (a,b):
 b.objects=[x for x in a.objects if ('head'in x.lower()or 'hand'in x.lower()or 'eye'in x.lower())and ('realistic'in x.lower()or 'anim'in x.lower()) and not any(k in x.lower()for k in ('body','prim','sculpt'))]
out={}
mesh=[]
for x in b.objects:
 if x.type!='MESH':continue
 md=x.data;ar=np.array([list(z.co) for z in md.vertices])
 if len(ar)>75000:continue
 print(x.name,len(ar),vec(ar.min(0)),vec(ar.max(0)),vec(x.scale),[m.type for m in x.modifiers])
 if x.asset_data:print('OWNER',x.asset_data.author,x.asset_data.license,x.asset_data.description)
 name=x.name
 out[name]=dict(mesh=md.name,low=vec(ar.min(0)),high=vec(ar.max(0)),location=vec(x.location),scale=vec(x.scale),artist=x.asset_data.author if x.asset_data else None,license=x.asset_data.license if x.asset_data else None)
 md.materials.clear();md.use_fake_user=True;mesh.append(md)
 np.save(v/'source'/(name.replace(':','-').strip()+'.npy'),ar)
(v/'source/geo.json').write_text(json.dumps(out,indent=2))
bpy.data.libraries.write(str(v/'source/head-hand.blend'),set(mesh),compress=True)
