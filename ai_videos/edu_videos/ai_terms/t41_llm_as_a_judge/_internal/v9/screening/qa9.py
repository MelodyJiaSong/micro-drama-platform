from pathlib import Path
import sys,subprocess,json
from concurrent.futures import ThreadPoolExecutor
def run(x):
 cp=subprocess.run([sys.executable]+x.split(),capture_output=True,encoding='utf8',errors='replace')
 print(x,cp.returncode,cp.stdout[-490:],cp.stderr[-550:],flush=True)
 return cp.returncode
if __name__=='__main__':
 assert len(list(Path('audio').glob('l*/*.wav')))==9
 assert not run('assemble.py')
 assert not run('guide.py')
 assert not run('manage.py publish')
 for p in ('atlas.html','map.html','script.md'):
  s=Path(p).read_text('utf8')
  assert not any(w in s for w in ['老师','答卷','批卷','批改','阅卷','考试','作文','订单','试卷','作业'])
 with ThreadPoolExecutor(3) as pool:
  results=list(pool.map(run,['maptest.py','test_manage.py','verify_release.py','check.py http://127.0.0.1:8850/']))
 assert not any(results)
