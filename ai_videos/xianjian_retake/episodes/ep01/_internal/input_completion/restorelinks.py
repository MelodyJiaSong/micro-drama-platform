from inventory import *
series=read(sh/'series.json')
before=read(w/'before_numbering/scene_assets.json')
for entry in series['scenes']:
 key=entry['part']+'_'+entry['id'];old=entry['sourceScene'];legacy=entry['part']+'_'+old
 source=read(sh/before['scenes'].get(legacy,before['scenes'].get(old))['sheet'])
 sc=scenes[key];p=sh/sc['sheet'];assert sha(p)==sc['sha256'];s=read(p)
 for a,b in zip(source['variants'],s['variants'],strict=True):
  for x,y in zip(a['shots'],b['shots'],strict=True):
   assert x['id']==y['sourceShot'] and x['used']==y['used'] and x['other']==y['other']
   if x.get('board'):
    y['board'].update(sourceShot=x['board']['shot'],sourceScene=x['board']['scene'])
   for seg in y['clips']:seg['sourceScene']=old
 s.pop('revision');entry['revision']=s['revision']=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest()
 save(p,s);sc['sha256']=sha(p)
save(sh/'series.json',series);save(sel,doc)

