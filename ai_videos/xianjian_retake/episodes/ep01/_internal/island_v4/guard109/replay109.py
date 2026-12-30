from base109 import *
pal=R/'Pal98/_capture';sys.path.insert(0,str(pal))
from replay import newfolder
from frames import Frames
os.chdir(R)
for ident,folder,action in [('approach',pal/'part01',962428),('hold',W.parent/'lotus2/guard',1000068)]:
 d=newfolder(G/ident)
 if ident=='approach':
  seq=(folder/'actions.txt').read_text('utf8').splitlines();seq=seq[:seq.index('K198')]
 else:seq=rd(folder/'walk.json')
 cmds='\n'.join(seq)+'\n?\nQ\n'
 (d/'actions.txt').write_text(cmds,encoding='utf8')
 res=sp.run([pal/'pal_rec.exe','0','1'],cwd=d,input=cmds.encode(),capture_output=True,timeout=130)
 assert res.returncode==0,res.stderr[-200:]
 new=Frames(d);old=Frames(folder)
 logs=[(r.t,r.k,r.a) for r in new.logs if action<=r.t<action+720 and r.k in ('sfx','player')]
 print(ident,new.n,logs,flush=True)
 assert logs[:3]==[(action,'player',0),(action+160,'sfx',5),(action+280,'sfx',1)]
 assert all(new.still(new.at(tm)).tobytes()==old.still(old.at(tm)).tobytes()for tm in range(action-200,action+800,20))
 save(W/(ident+'.json'),dict(seek=action,inputs=sha(d/'actions.txt'),events=sha(d/'events.tsv'),frames=sha(d/'frames.dat'),matched=50,log=logs,original=rel(folder),engine=sha(pal/'pal_rec.exe')))
 new.close();old.close()

