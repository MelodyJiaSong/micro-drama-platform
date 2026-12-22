from publish import *
for n in ('browserqa','through'):
 s=(a/(n+'.py')).read_text(encoding='utf8').replace('from review import *','from publish import *').replace('board(n)','new(n)')
 if n=='browserqa':s=s.replace("    save(w/('web'+sys.argv[1]+'.json'),checked)","    for record in checked:save(w/f\"web{record['n']}.json\",record)")
 (w/(n+'.py')).write_text(s,encoding='utf8')
if __name__=='__main__':
 ns=sys.argv[1:]
 with cf.ThreadPoolExecutor(2)as pool:
  def test(t):
   with (w/(t+'_'+ns[0]+'.log')).open('w',encoding='utf8')as log:
    return subprocess.run([sys.executable,w/(t+'.py'),*ns],stdout=log,stderr=subprocess.STDOUT).returncode
  print(list(pool.map(test,['browserqa','through'])))
