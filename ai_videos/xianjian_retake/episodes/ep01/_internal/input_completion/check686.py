from base import *
from tools.asset_registry import registry
r=registry(d)
print(len(r.packages),collections.Counter(p.status for p in r.packages),collections.Counter(g for p in r.packages for g in p.gaps()).most_common(10))
print(len({(e.instance,e.area) for e in r.environments.values()}))
print(collections.Counter(a.status for a in r.assets if a.path.endswith('.blend')))
print(collections.Counter(g for e in r.environments.values() for s in [e,*e.variants.values()] for g in s.gaps()).most_common(9))
print(read(d/'_internal/asset_acceptance.json').keys())
