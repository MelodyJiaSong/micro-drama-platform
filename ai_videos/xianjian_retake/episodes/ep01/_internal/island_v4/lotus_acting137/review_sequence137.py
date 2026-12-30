from episode import *
def run_reviews():
 stage,*tasks=sys.argv[1:]
 assert stage in ['episode','cut']
 assert len(set(tasks))==len(tasks)
 for name in tasks:
  run=Path(read(u/'qc/runs.json')[stage])
  slot=next(r['slots']['a']for r in read(run/'checklist.json')['items']if r['id']==name)
  if slot['status']=='done':continue
  assert slot['status']=='pending' and not slot.get('agents'),name
  rc=sp.run([sys.executable,str(u/'review180.py'),stage,name])
  if rc.returncode:sys.exit(rc.returncode)
if __name__=='__main__':run_reviews()