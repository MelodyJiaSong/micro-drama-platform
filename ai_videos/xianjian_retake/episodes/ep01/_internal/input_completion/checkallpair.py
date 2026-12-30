from base import *
import requests,concurrent.futures
def check(k):
 r=requests.get("http://127.0.0.1:8766/api/environment-home",params=dict(drama=d.name,card=k),timeout=50)
 r.raise_for_status()
 env=r.json()
 assert env['card']==k and len(env['previews'])==4
 assert env['missing'] and env['master']==reg['environments'][k]['master']
 return len(env['shots'])
with concurrent.futures.ThreadPoolExecutor(2) as pool:
 counts=list(pool.map(check,reg['environments']))
 print(len(counts),sum(counts))

