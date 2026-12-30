"""从实际工程的实测输出读数，尽早发现几何问题。只有正式独立验收可以用于发布。"""
import sys,traceback
from types import SimpleNamespace as NS
from catalog698 import *
from tools import environment_review as er
def file(q):return er.File(path=q.as_posix(),sha256=sha(q))
m=R/sys.argv[1];fails=[]
for site in ['yuhang','yuhang_after']:
 load=lambda part:read(m/(site+'_'+part+'.json'))
 layout=load('layout')
 base=m/(site+'_689.blend')
 proj=sha(base);sig=sha(m/(site+'_layout.json'))
 proofs=NS(anchorGeometry=file(m/(site+'_anchors.json')),evaluation=file(m/(site+'_measure.json')))
 for card in layout:
  s=NS(instance=site,space='yuhang.'+card,project=proj,layout=sig,measurements=proofs,details={},comparisons={})
  if card=='inn':
   from guest_receipts691 import extras
   s.details={k:NS(path='inn_'+v+'.jpg')for k,v in extras[card].items()}
  def audit(name,fn):
   try:return fn()
   except FileNotFoundError as e: print('pending',site,card,name)
   except Exception as exc:
    fails.append((site,card,name,type(exc).__name__,str(exc)))
    tb=traceback.extract_tb(exc.__traceback__)[-1];print('ERROR',*fails[-1],tb.lineno,flush=True)
  audit('objects',lambda:er.check_anchor_geometry(d,s))
  audit('contact',lambda:er.check_traversal(s,load('through')))
  audit('light',lambda:er.check_inn_envelope(s,load('light_envelope')))
  audit('camera',lambda:er.check_visibility(s,load('visibility')))
  if card!='sickbed':audit('walk',lambda:er.check_dressed_routes(s,load('actor_'+card)))
  if card in ('loft','west'):
   audit('spacing',lambda:er.check_gallery_spacing(load('gallery')))
  if card in ('loft','west','bed'):
   audit('doors',lambda:er.check_door_opening(s,load('leaves')))
  if card in ('hall','inn','loft'):
   audit('state',lambda:er.check_inn_state(s,load('state')))
  if card in ('lower','annex','kitchen','hall','inn','middle','west','loft','sickbed'):
   neighbor=er.INN_EXTENSION.get(s.space,s.space).split('.')[-1]
   grid=read(R/'game'/('walkable_'+('apron' if neighbor=='inn' else neighbor)+'.json'))
   pts,touched=er.check_grid(grid)
   audit('survey',lambda:er.check_projection(s,load('survey_'+neighbor),pts))
  print('reviewed geometry',site,card,flush=True)
print('faults',len(fails))
raise SystemExit(int(bool(fails)))
