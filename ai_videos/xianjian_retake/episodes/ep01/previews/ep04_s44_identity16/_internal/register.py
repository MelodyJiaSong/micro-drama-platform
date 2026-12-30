from pathlib import Path
import json,hashlib
z=Path(__file__).resolve().parent
p=z.parents[2]/'_internal/reference_use.json'
raw=p.read_bytes();data=json.loads(raw)
for n in range(1,9):
 for path,purpose in [(z/'art'/('master.png' if n==1 else f'plate{n}.png'),'plate'),(z/f'camera{n}.png','layout'),(z/f'stage{n}.png','layout')]:
  h=hashlib.sha256(path.read_bytes()).hexdigest()
  assert h not in data['review']
  uses=data['allowed'].setdefault(h,[])
  if purpose not in uses:uses.append(purpose)
for row in json.loads((z/'sources.json').read_bytes()).values():
 h=hashlib.sha256(Path(row['files']['card']).read_bytes()).hexdigest()
 assert h not in data['review']
 uses=data['allowed'].setdefault(h,[])
 if 'identity' not in uses:uses.append('identity')
t=p.with_suffix('.s44.tmp');t.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
assert raw==p.read_bytes()
t.replace(p)
