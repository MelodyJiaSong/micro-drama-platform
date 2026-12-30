from pathlib import Path
import sys,subprocess,json
from concurrent.futures import ThreadPoolExecutor
def run(x):
 cp=subprocess.run([sys.executable]+x.split(),capture_output=True,encoding='utf8',errors='replace')
 print(x,cp.returncode,cp.stdout[-550:],cp.stderr[-500:],flush=True)
 return cp.returncode
if __name__=='__main__':
 assert Path('mix/5b/preview.wav').exists() and all(Path(f'mix/{i}/transcript.json').exists() for i in range(1,5))
 assert not run('finish.py')
 assert len(json.loads(Path('timing.json').read_text('utf8')))==40
 assert not run('guide.py')
 assert not run('manage.py publish')
 with ThreadPoolExecutor(3) as pool:
  results=list(pool.map(run,['maptest.py','test_manage.py','verify_release.py','check.py http://127.0.0.1:8849/']))
 assert not any(results)
