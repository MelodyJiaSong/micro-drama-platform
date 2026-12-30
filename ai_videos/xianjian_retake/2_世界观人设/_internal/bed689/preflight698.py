"""只读验证候选资产的来源链、空间坐标和两层剖面导航。"""
import runpy
from catalog698 import *
from tools import asset_registry as ar,environment_review as er
from types import SimpleNamespace as NS
v=sys.argv[1];m=R/v
a=runpy.run_path(str(R/'publishInn698.py'))
tree=a['r']._spatial
entries={x.id:x for x in a['r'].assets}
results=set()
def inspect(key):
 if key in results:return
 ref=entries[key]
 if key in {kind+'688_'+k for k in STATES for kind in ('inn','plan')}:
  assert key.endswith(ref.subject) and ref.status=='retired' and ref.kind in ('geometry','plan')
  ar.verify_file(root,ref);results.add(key);return
 assert ref.category=='背景'and ref.status!='retired'and ref.subject in CARDS|STATES|{'yuhang.'+c for c in CARDS},(key,ref.subject,ref.kind,ref.status)
 ar.verify_file(root,ref);results.add(key)
 for next_item in ref.sources:inspect(next_item.id)
for key in a['added']: inspect(key)
print("sources",len(results))
for key in sorted(STATES):
 file=m/(key+'_sections.json')
 if not file.exists():continue
 record=read(file)
 for card in ('hall','loft'):
  paths=[m/'inspection'/('house_'+key)/(c+'.jpg') for c in er.SECTION_ROOMS[card]]
  s=NS(instance=key,space='yuhang.'+card,project=sha(m/(key+'_689.blend')),layout=sha(m/(key+'_layout.json')),details={x.name:er.File(path=x.as_posix(),sha256=sha(x))for x in paths})
  result=er.check_sections(s,record)
  top=er.inn_floor_map(s,record,tree)
  print(key,card,result,[(g['card'],round(g['x'],2),round(g['y'],2))for g in top['pins']])
  save(m/(key+'_'+card+'_maptest.json'),top)

