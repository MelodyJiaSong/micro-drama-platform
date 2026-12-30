from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,hashlib
z=Path(__file__).resolve().parent
d=z.parents[4];art=d/'2_世界观人设';lib=art/'_internal/asset_library'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def store(src,dest):
 dest.parent.mkdir(exist_ok=True,parents=True)
 if dest.exists():assert sha(dest)==sha(src),dest
 else:shutil.copyfile(src,dest)
 return dest
book=json.loads((art/'_internal/continuity.json').read_bytes())
info={}
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',args=['--force-color-profile=srgb'])
 for cid,ver,label in [('c1','X48B','xiaoyao'),('c34','LY45','LY45'),('c35','L57','laolao')]:
  card=next(x for g in book['groups'] for x in g['cards'] if x['id']==cid)
  folder=lib/cid/(ver+'-01');orig=next((art/'characters').glob(cid+'_*'))
  views=z/'cast/linger_views.png' if cid=='c34' else Path(card['images'][1]['path']).resolve() if cid=='c1' else next((orig/'views').glob('*views.png'))
  anchor=Path(card['images'][0]['path']).resolve()
  face=Path(card['images'][1]['path']).resolve() if cid=='c34' else anchor
  sources={'portrait':anchor,'views':views,'expressions':z/'cast'/(label+'_faces.png'),'voice':next((orig/'views').glob('*_audio.mp3'))}
  if cid=='c34':
   sources.update(half=face,smile=face.parent/'LY31.png',base=z.parents[1]/'ep04_s44_smiles15/_internal/cast/linger_views.png')
  if cid=='c1':
   sources.update(smile=Path(card['images'][2]['path']).resolve(),sorrow=z/'cast/active/sorrow.png',anger=z/'cast/active/anger.png')
  files={k:store(p,folder/(k+p.suffix)) if p.is_relative_to(d/'episodes') else p for k,p in sources.items()}
  h=1250
  html=z/(cid+'.html')
  html.write_text('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#e8e4e1;display:grid;gap:8px;grid-template-columns:2092px 1000px;grid-template-rows:1250px 1280px}img{width:100%;height:100%;object-fit:contain;background:#e8e4e1}img:last-child{grid-column:span 2}</style>'+''.join(f'<img src="{p.as_uri()}">' for p in [files['views'],face,files['expressions']]),'utf8')
  page=br.new_page(viewport={'width':3100,'height':2538});page.goto(html.as_uri())
  assert page.locator('img').evaluate_all('imgs=>imgs.every(i=>i.naturalWidth>0)')
  path=z/(cid+'.png');page.screenshot(path=str(path));page.close()
  files['card']=store(path,folder/'card.png')
  info[cid]=dict(version=ver+'-01',name=card['name'],files={k:p.relative_to(Path.cwd()).as_posix() for k,p in files.items()})
 br.close()
for n in range(1,9):
 for src,slot in [(z/'art'/('master.png' if n==1 else f'plate{n}.png'),'plate'),(z/f'camera{n}.png','overhead'),(z/f'stage{n}.png','blocking')]:
  store(src,lib/'s44'/f'st{n}'/(slot+'.png'))
(z/'sources.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
