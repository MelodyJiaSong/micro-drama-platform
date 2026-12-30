from maps import *
reg=json.loads((e/'_internal/reference_use.json').read_text('utf8'))
print(str(reg['assets'])[:350])
seen={}
for p in (e/'previews').glob('ep03*/preview.json'):
 d=json.loads(p.read_text('utf8'))
 for g in d.get('seedance',{}).get('groups',[]):
  for r in g['inputs']:
   if reg['allowed'].get(r['sha256'])==['plate']:seen[r['sha256']]=r['path']
print(len(seen));print('\n'.join(str(k)+' '+Path(p).name for k,p in enumerate(seen.values()))[:900])
save(w/'plates.json',list(seen.values()))
