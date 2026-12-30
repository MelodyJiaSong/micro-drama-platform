from breezefilm import *
from breezeedits import tune
tune()
assert all(stored(k)for k in keys)
assert len(list((T/'checks').glob('*/state.json')))==len(keys)
arrange(keys)
assert rd(cut/'mix.json')['fightvoice']==(W/'performance/cuts.json').exists()
for k,a,b,r,d in rd(cut/'mix.json')['parts']:assert r==window(k)
assert len(cuewords())==109
print('TRIMS READY',flush=True)
render_movie()
mapping()
frames()
