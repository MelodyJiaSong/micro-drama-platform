import json,hashlib
from pathlib import Path
from html.parser import HTMLParser
from PIL import Image,ImageDraw
import pymupdf
p=Path('ai_videos/edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries')
w=p/'research/review/r3/work/facts__a'
old=Path('.audit/adhoc_agents/2026-11-28/hotspot-two-hooks-131/before/topic')
s=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
ledger=json.loads((p/'media_ledger.json').read_text(encoding='utf-8'))
prior=json.loads((old/'media_ledger.json').read_text(encoding='utf-8'))
priorids={x['id']:x for x in prior['items']}
rows=[]
for i in ledger['items']+ledger['excluded_items']:
 f=p/i['local'];oldi=priorids.get(i['id']);r={'id':i['id'],'local':i['local'],'hash_match':s(f)==i['sha256'],'size_match':f.stat().st_size==i['bytes'],'old_hash_match':s(f)==oldi['sha256'] if oldi else None}
 if f.suffix=='.pdf':r['pages']=len(pymupdf.open(f))
 elif f.suffix in ['.png','.webp','.jpg']:r['size']=Image.open(f).size
 rows.append(r)
print('ASSETS',json.dumps(rows,ensure_ascii=False))
print('GROUPS',[(g,sum(i['primary_selling_point']==g for i in ledger['items'])) for g in ['SP1','SP2']])
newclaims=json.loads((p/'claims.json').read_text(encoding='utf-8'))['claims'];oldclaims=json.loads((old/'claims.json').read_text(encoding='utf-8'))['claims'];oc={x['id']:x for x in oldclaims}
print('CLAIM_CHANGES',[(c['id'],[k for k in c if c[k]!=oc[c['id']].get(k)]) for c in newclaims if c['id'] in oc])
selection=json.loads((p/'selection.json').read_text(encoding='utf-8'))
print('MODULE1',[(i['snapshot'],s(Path(i['snapshot']))==i['sha256']) for i in selection['inputs']])
(w/'asset_check.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.items=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ['script','style']:self.skip+=1
 def handle_endtag(self,t):
  if t in ['script','style']:self.skip=max(0,self.skip-1)
 def handle_data(self,d):
  if not self.skip and d.strip():self.items.append(d.strip())
for n in ['aaa_information_2020','iihs_attention_2024']:
 parser=Parser();parser.feed((p/'research/sources'/f'{n}.html').read_text(encoding='utf-8'));(w/f'{n}.txt').write_text('\n'.join(parser.items),encoding='utf-8')
doc=pymupdf.open(p/'assets/source/01_driver_attention/M13_aaa_information_study_2020.pdf')
for i in [0,6,13]:
 (w/f'M13_p{i+1}.txt').write_text(doc[i].get_text(),encoding='utf-8');doc[i].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(w/f'M13_p{i+1}.png')
checks=json.loads((p/'research/preview_checks.json').read_text(encoding='utf-8'))['items']
shots=[]
for i in checks:
 f=Path(i['screenshot']);im=Image.open(f).convert('RGB');im.thumbnail((960,540));tile=Image.new('RGB',(960,565),'white');tile.paste(im,(0,25));ImageDraw.Draw(tile).text((5,5),i['id'],fill='black');shots.append(tile)
for j in range(0,len(shots),4):
 sheet=Image.new('RGB',(1920,1130),'white')
 for k,tile in enumerate(shots[j:j+4]):sheet.paste(tile,((k%2)*960,(k//2)*565))
 sheet.save(w/f'preview_contact_{j//4+1}.jpg')
(w/'screenshot_hashes.json').write_text(json.dumps([{'id':i['id'],'file':i['screenshot'],'sha256':s(Path(i['screenshot']))} for i in checks],indent=2),encoding='utf-8')
