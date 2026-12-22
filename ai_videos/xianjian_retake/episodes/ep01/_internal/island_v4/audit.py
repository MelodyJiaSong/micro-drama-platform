from send import *
ka=read(I/'battle/keys.json')
allkeys=sorted(set(ka+read(I/'drama/keys.json')))
shots,problem=shot_pack.episode_problems(ep);assert not problem
z={j['id']:j for j in shots}
group=allkeys+[x for k in allkeys for x in z[k]['shots']]
assert len(set(group))==len(group)==171
def check(k):
 h=z[k];p=pack6(k)
 if h.get('stale'):return k,h['stale']
 if shot_pack.state(p,h)!='ok':return k,shot_pack.state(p,h)
 if any(x['kind']=='video' for x in h['refs']):return k,'motion'
 if any('planning' in x['path']for x in h['refs']):return k,'board'
 bugs=reference_use.inspect_pack(root,ep,p,read(p/'manifest.json'))
 if bugs:return k,bugs
 return k,'ok'
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as pool:state=dict(pool.map(check,group))
errors={k:v for k,v in state.items() if v!='ok'}
save(I/'current.json',dict(filming=sha(ep/'filming.json'),prompt=sha(pp),state=state,failures=errors))
print('verified',len(state),errors);assert not errors
