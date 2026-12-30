from base import *
import urllib.request as u,time
t=time.time()
r=json.load(u.urlopen('http://127.0.0.1:8766/api/asset-library?drama=xianjian_retake',timeout=90))
print(time.time()-t,collections.Counter(a.get('fileState') for a in r['assets']))
table={a['id']:a for a in r['assets']}
print(collections.Counter(sum(table[s['id']]['fileState']=='ready' for s in [h['master'],h['layout'],h['blender'],*h['views'].values()]) for e in r['environments'].values() for h in [e,*e.get('variants',{}).values()]))
print(collections.Counter(sum(table[p[k]['id']]['fileState']=='ready' for k in ['portrait','views','card','expressions','voice'] if k in p) for p in r['packages']))

