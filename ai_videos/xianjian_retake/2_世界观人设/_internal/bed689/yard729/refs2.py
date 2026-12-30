import json,sys,hashlib,pathlib
from PIL import Image
e=pathlib.Path(__file__).parent
r=json.loads((e.parents[3]/'_internal/asset_registry.json').read_text('utf8'))
print('meta',str(next(v for v in r['assets'] if v.get('id')=='hd114_yuhang_inn_plan'))[:450])
print('m38 paths',str(json.loads((e.parent/'m38/yuhang_innviews.json').read_text('utf8')))[:380])
print('plate',[(k,str(v.get('blender',''))[:158])for k,v in r['buildings'].items()if k.startswith('yuhang')])
print('env',[(k,v.get('cameras',{}).get('inn')) for k,v in r['buildings'].items()if k.startswith('yuhang')])
print('image_meta',[(k,v.get('path','')) for v in r['assets'] for k in [v.get('id','')] if 'hd114_yuhang' in k and '_inn_' in k])

