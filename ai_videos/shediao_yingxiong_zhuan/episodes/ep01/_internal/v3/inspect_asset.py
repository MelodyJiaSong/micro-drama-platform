from pathlib import Path
import bpy
v=Path(__file__).resolve().parent
with bpy.data.libraries.load(str(v/'source/human_base_meshes_bundle.blend'),link=False)as (a,b):
 print('NAMES',a.objects);print('MESHES',a.meshes); print('credits',a.texts)
 b.objects=[x for x in a.objects if any(k in x.lower()for k in ['head','eye','anim','hand','cavity']) and 'stylized' not in x.lower()]
for x in b.objects:
 if not x or x.type!='MESH':continue
 print('GEO',x.name,x.data.name,len(x.data.vertices),list(x.scale),list(x.location),[e.name for e in x.data.uv_layers],[(m.name,m.type)for m in x.modifiers])
 if x.asset_data:print('author',x.asset_data.author,x.asset_data.license,x.asset_data.description)
