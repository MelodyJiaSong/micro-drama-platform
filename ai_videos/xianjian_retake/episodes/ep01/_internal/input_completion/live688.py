from base import *
import urllib.request
def get(url):
 return json.load(urllib.request.urlopen('http://127.0.0.1:8766/api/'+url,timeout=100))
m=get('environment-tree?drama=xianjian_retake&spatial=true')
cards={(i['id'],c['id']):(c['space'],c['deck']) for s in m['sites'] for i in s['instances'] for a in i['areas'] for c in a['cards']}
print('spatial',len(m['tree']['nodes']),len(cards),sum(c['count'] for s in m['sites'] for i in s['instances'] for a in i['areas'] for c in a['cards']),flush=True)
rows=read(w/'audit688.json')['rows']
book=read(art/'_internal/continuity.json')
targets={(g['id'],c['id'])for g in book['groups'] if g['kind']=='background' for c in g['cards']}
errors=[]
for k,row in rows.items():
 node,deck=cards[row['instance'],row['card']]
 if node!=row['space'] or (deck,row['card']) not in targets:errors.append(k)
print('broken',len(errors),errors[:5],flush=True)
sample=next(k for k,v in rows.items() if v['space']=='yuhang.bed').rsplit('_',1)[0]
s=get('seedance-inputs?scene=xianjian_retake%2Fep01%2F'+sample)
print('sample',sample,s.keys(),flush=True)
def find(m):
 if isinstance(m,list):
  for x in m:yield from find(x)
 elif isinstance(m,dict):
  if type(m.get('environment'))==dict:yield m['environment']
  else:
   for x in m.values():yield from find(x)
print([(v.get('space'),v.get('card')) for v in find(s)][:12],flush=True)

