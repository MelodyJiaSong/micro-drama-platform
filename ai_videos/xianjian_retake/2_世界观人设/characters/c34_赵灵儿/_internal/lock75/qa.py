from publish import *
ns=sys.argv[1:]
def test(t):
 with (w/(t+'_'+ns[0]+'.log')).open('w',encoding='utf8')as log:
  return subprocess.run([sys.executable,w/(t+'.py'),*ns],stdout=log,stderr=subprocess.STDOUT).returncode
with cf.ThreadPoolExecutor(2)as pool:
 r=list(pool.map(test,['browserqa','through']));print(ns,r)
 assert not any(r)
