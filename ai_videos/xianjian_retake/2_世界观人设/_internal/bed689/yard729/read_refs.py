from pathlib import Path
import json
e=Path(__file__).resolve().parent
ref=e.parents[3]/'_internal'
def read(name):return json.loads((ref/(name+'.json')).read_text('utf8'))
s=read('environment_surveys')
q=read('environment_spaces'); r=read('asset_registry')
print('surveys',str(s.get('yuhang/inn'))[:420])
print('node',str(q['nodes']['yuhang.inn'])[:840])
print('env',str(r['environments'].get('inn'))[:980])
print('env names', [x for x in r['environments'] if 'inn'in x])
print('ref',str(r['environments'].get('yuhang.inn'))[:320])
print('bld',str(r['buildings'].get('yuhang'))[:660])
print('group',[(k,v['title'])for k,v in q['nodes'].items()if v.get('site')=='yuhang' and v.get('kind')!='机位'][:17])
print('source samples',[(k,str(v)[:110])for k,v in s.items() if any(x in k for x in ['well/','lane/','dry/','shore/'])])
