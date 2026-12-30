from code import *
edit('tools/asset_registry.py',(r'indent=2)+"\\n","utf8")',r'indent=2)+"\n","utf8")'),('        frames={}\n',''))
from base import *
for g in read(art/'_internal/continuity.json')['groups']:
 if g.get('kind')=='background':print(g['name'],','.join(dict.fromkeys(reg['environments'][x['id']]['instance'] for x in g['cards'] if x['id'] in reg['environments'])))

