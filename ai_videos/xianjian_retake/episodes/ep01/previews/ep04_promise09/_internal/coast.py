from maps import *
reg=json.loads((e/'_internal/reference_use.json').read_text('utf8'))
ps={}
for name in ['ep03_grove_guard109','ep03_grove_action108','ep03_grove_final111','ep03_lotus_take139']:
 d=json.loads((e/'previews'/name/'preview.json').read_text('utf8'))
 for g in d.get('seedance',{}).get('groups',[])[:5]:
  for r in g['inputs']:
   if '场景' in r['role'] and r['kind']=='image' and r['sha256'] not in reg['review']:ps[r['sha256']]=r['path']
for p in (art/'background').rglob('dock*.png'):
 if sha(p) not in reg['review']:ps[sha(p)]=p.as_posix()
sheet=Image.new('RGB',(900,625))
for k,p in enumerate(list(ps.values())[:20]):
 print(k,p[-45:])
 im=Image.open(p);im.thumbnail((225,125));sheet.paste(im,(225*(k%4),125*(k//4)))
sheet.save(w/'coast.jpg');save(w/'coast.json',list(ps.values()))
