from base53 import *
r=read(W/'ready.json');s=r['source_snapshot'];t=C.snapshot(D)
ch={k:[s.get(k),t.get(k)]for k in set(s)|set(t) if s.get(k)!=t.get(k)}
print(len(ch),list(ch)[:15]);save(W/'diff.json',ch)
assert all(sha(k)==h for k,h in r['inputs'].items())
assert all(sha(k)==h for v in r['items'].values()for k,h in v['evidence'].items())
print('all inputs and evidence unchanged')
