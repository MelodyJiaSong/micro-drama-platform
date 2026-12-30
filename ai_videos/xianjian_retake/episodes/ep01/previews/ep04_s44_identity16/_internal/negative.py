import json,sys,copy
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.seedance_schema import validate_plan
plan=json.loads((Path(__file__).parent.parent/'preview.json').read_bytes())['seedance']
for mutate in [lambda g:g['inputs'].pop(1),lambda g:g['inputs'].pop(2),lambda g:g['inputs'][3].update(character='赵灵儿'),lambda g:g['inputs'][3]['emotions'].reverse(),lambda g:g['promptSpec']['shots'][0]['dialogue'][0].update(endMs=9900),lambda g:g['promptSpec']['shots'][0]['beats'][0].update(startMs=80),lambda g:g['inputs'][0].update(tag='@图片9'),lambda g:g.update(prefix='缺失')]:
 draft=copy.deepcopy(plan);mutate(draft['groups'][1])
 try:validate_plan(draft,required=True)
 except ValueError as ex:print(str(ex)[:72])
 else:raise ValueError('bad data allowed')
validate_plan(plan,required=True)

