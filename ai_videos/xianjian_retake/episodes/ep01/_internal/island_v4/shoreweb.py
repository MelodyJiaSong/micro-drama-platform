from scout import *
from concurrent.futures import ThreadPoolExecutor
import subprocess
if len(sys.argv)==1:
 def test(i):
  r=subprocess.run([sys.executable,'-u',str(I/'shoreweb.py'),'ep03_ly45_finish',str(i)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8')
  print(i,r.returncode,r.stdout[-390:],flush=True)
  return r.returncode
 with ThreadPoolExecutor(3)as pool:assert sum(pool.map(test,range(3)))==0
 print('all 238 markers passed in Chrome')
else:
 shard=int(sys.argv.pop())
 f=(I/'airweb2.py').read_text('utf8')
 f=f.replace("if not pos%25:","if pos%3!=shard:continue\n   if not pos%25:").replace("'seekfull_'","'shard'+str(shard)+'_'")
 exec(f)

