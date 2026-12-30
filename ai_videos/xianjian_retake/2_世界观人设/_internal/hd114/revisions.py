from pathlib import Path
import json,time
w=Path(__file__).parent
_cache={}
_until=0
def revision(i,c,v):
 global _cache,_until
 if time.monotonic()>_until:
  for tries in range(6):
   try:
    _cache=json.loads((w/'revisions.json').read_bytes());_until=time.monotonic()+.4
    break
   except PermissionError:
    if tries==5:raise
    time.sleep(.1)
 return _cache.get(i+'/'+c+'/'+v,'')
def dest(i,c,v):
 return ('inn_gate' if c=='inn' else c)+('_r2' if revision(i,c,v) else '')
def extra(i,c,v):
 return revision(i,c,v)

