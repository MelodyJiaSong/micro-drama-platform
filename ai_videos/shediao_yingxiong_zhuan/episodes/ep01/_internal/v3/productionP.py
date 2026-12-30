"""第一集试映。保留原色片和墨片，把整场重排的镜头存入独立目录，并由当前版本选择器组装。"""
import sys
from pathlib import Path
import brush as ink
import sprocket as cine

def rerouted(q):
 # Compare to the original record of the first cut. Frames for the earlier mount stay verifiable.
 prior=set(cine.get(cine.V/'qc/compares/inn/tailor.json'))
 current=set(cine.get(cine.V/'tailor.json'))
 assert prior<=current
 return q['place'] in (current-prior)

def protect(module):
 base=module.stamps
 def stamps(q):
  folder,root,stamp,ref,report=base(q)
  if rerouted(q):
   folder=folder.parent/'tailor'/folder.name
   folder.mkdir(parents=True,exist_ok=True)
   report['staging']=cine.sha(Path(__file__))
   report['acting']=cine.sha(root.parent/'assembly.json')
  return folder,root,stamp,ref,report
 module.stamps=stamps

def run(mode,command,*targets):
 m={'film':cine,'python':ink}[mode]
 protect(m)
 assert command in ('write','verify','assemble')
 if command=='assemble':
  assert not targets
  m.assemble()
  return
 assert targets
 for target in targets:
  shots=[q for q in m.tl if target in (q['place'],q['sid'],'all')]
  assert shots,target
  for q in shots:
   if command=='verify':print(q['sid'],m.verify_sources(q)['unique'],flush=True)
   else:m.process(q)

if __name__=='__main__':run(*sys.argv[1:])
