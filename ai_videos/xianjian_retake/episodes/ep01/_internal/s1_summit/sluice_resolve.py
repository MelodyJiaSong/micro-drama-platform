from sluice_assets import *
def restore(f,refs):
 if f.exists():return
 log=f.with_suffix('.log')
 assert 'ConnectionResetError'in log.read_text('utf8',errors='replace')
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(f)]+[v for x in refs for v in ('--ref',rel(x))]+['--prompt-file',rel(f.with_suffix('.txt'))]
 with f.with_suffix('.recover.log').open('xb')as o:rc=subprocess.run(cmd,cwd=root,stdout=o,stderr=subprocess.STDOUT).returncode
 print(stamp(),f.stem,f.exists(),rc,flush=True)
 if f==pin and f.exists():hatchset()
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:
  jobs=[pool.submit(restore,f,refs) for f,refs in [(pin,[room]),(woman,[s33,ghost]),(ravine,[river])]]
  for j in jobs:j.result()

