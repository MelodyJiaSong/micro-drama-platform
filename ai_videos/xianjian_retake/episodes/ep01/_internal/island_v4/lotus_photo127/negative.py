from base import *
from tools import preview_handoff as vh
from PIL import Image
import re
z=read(Z/'preview.json');new=z['seedance']['groups']
source=Z/'preview.json'
ledger=read(Z/'_internal/appearance.json')
samples=Path('ai_videos/_internal/eval_cases/appearance-slot')
for side in ['before','after']:
 pair=Image.open(samples/side/'picture.png')
 target=Image.open(samples/side/'reference.png')
 assert vh.same_pixels(target,pair.crop((pair.width//2,0,pair.width,pair.height)))==(side=='after')
def check_bad(g,case,why):
 try:vh.check_appearance(g,case,Path)
 except ValueError as e:
  assert why in str(e),str(e)
  return str(e)
 raise AssertionError('漏判 '+g['id'])
report={}
for prev,g in zip(gs,new):
 gid=g['id'];c=ledger[g['shots'][0]['staging']['key']]
 a,b=g['inputs'][:2]
 assert a['sha256']==c['sha256']
 assert b['role'].startswith('场景主图')
 oldbg=next(f for f in prev['inputs'] if f['role'].startswith('场景主图'))
 assert oldbg['sha256'] not in [f['sha256']for f in g['inputs']]
 assert g['suffix']==prev['suffix']
 assert g['shots'][0]['text'].replace(g['shots'][0]['staging']['view'],'@图片1')==prev['shots'][0]['text']
 assert [f['sha256'] for f in g['inputs'] if f['kind']=='audio']==[f['sha256'] for f in prev['inputs'] if f['kind']=='audio']
 assert all('review-only'!=f['role'] for f in g['inputs'])
 changed={**g,'inputs':[dict(oldbg,tag=a['tag'],name=a['name'],role=a['role']),*g['inputs'][1:]]}
 missing=check_bad(prev,c,'缺少指定')
 wrong=check_bad(changed,c,'不一致')
 report[gid]=dict(old=missing,relabeled=wrong,replaced=oldbg['sha256'],expected=c['sha256'],camera=b['sha256'],position=prev['inputs'][0]['sha256'])
assert z['items']==doc['items'] and z['pairedPreview']==doc['pairedPreview'] and z['sha256']==doc['sha256']==sha(doc['video'])
assert all(s=={'before':False,'after':True} for s in read(F/'pairs.json')['TC-0060']['observations'])
assert not read(F/'ui60.json')['errors']
full=vh.check(z,spatial=True);print(full,len(report))
dump(F/'guard.json',dict(source=sha(source),handoff=full,prior=len(report),relabel=len(report),report=report,eval=read(F/'pairs.json')['TC-0060']))

