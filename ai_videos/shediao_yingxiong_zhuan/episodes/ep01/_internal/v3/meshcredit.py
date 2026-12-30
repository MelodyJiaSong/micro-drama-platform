from pathlib import Path
import bpy,json
v=Path(__file__).resolve().parent
with bpy.data.libraries.load(str(v/'source/human_base_meshes_bundle.blend'),link=False)as (a,b):
 b.collections=[x for x in a.collections if 'head' in x.lower() and 'anim' in x.lower()]
 b.objects=['realistic_head_animation']
data=[]
for x in b.collections+b.objects:
 if x:
  if x.asset_data:data.append(dict(name=x.name,author=x.asset_data.author,license=x.asset_data.license,copyright=x.asset_data.copyright,description=x.asset_data.description))
  else:print(x.name,'no asset data')
print(data)
(v/'source/head-license.json').write_text(json.dumps(data))
