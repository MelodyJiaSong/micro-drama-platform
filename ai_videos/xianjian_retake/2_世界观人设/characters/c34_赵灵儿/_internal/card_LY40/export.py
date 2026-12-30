from create import *
from playwright.sync_api import sync_playwright
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','2','-filter_threads','2',*map(str,args)],check=True)
def src(k):
 if k in chosen:return refs/(k+'.png')
 select=read(w/'select.json') if (w/'select.json').exists() else {}
 return w/(select.get(k,k)+'.png')
def qc(keys):
 for k in keys:
  f=src(k)
  assert f.is_file()
  vf='scale=1000:-2' if k.startswith('F') else 'scale=380:570'
  ff('-i',f,'-vf',vf,'-frames:v',1,'-q:v',1,w/(k+'.jpg'))
def render(out):
 with sync_playwright()as rt:
  browser=rt.chromium.launch(channel='chrome',headless=True)
  pg=browser.new_page(viewport=dict(width=1480,height=1100),device_scale_factor=2)
  pg.goto((out/'index.html').as_uri()+'?print=1')
  pg.evaluate('Promise.all([...document.images].filter(im=>im.getAttribute("src")).map(im=>im.decode()))')
  for k in ('angles','expressions','card'):
   el=pg.locator('main' if k=='card'else '#'+k)
   el.screenshot(path=str(out/(k+'.jpg')),quality=96)
  browser.close()
 ff('-i',out/'card.jpg','-vf','scale=880:-2','-q:v',1,w/'poster.jpg')
def build():
 out=w/'pack';out.mkdir(exist_ok=True)
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 ev=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'card_LY40'in v]
 records=[];used=set()
 for k in chosen+list(tasks):
  f=src(k)
  assert f.exists(),k
  digest=sha(f)
  assert digest not in used
  used.add(digest)
  with Image.open(f)as im:
   im.verify()
   assert im.format=='PNG' and min(im.size)>=900 and ((im.width>im.height)==(k=='F01')),(k,im.size)
   print(k,im.size)
  if k in chosen:
   record=proof[k];assert digest==record['image']
  else:
   pair=[r for r in ev if Path(r['target'])==f and r['operation']=='image_gen'][-2:]
   req,res=pair
   assert req['event']=='request'and res['event']=='result'and res['request_id']==req['request_id'] and res['response']['returncode']==0
   assert [a['sha256']for a in req['request']['references']]==[sha(v)for v in pictures]
   record=dict(id=k,name=tasks[k][0],size=list(im.size),image=digest,source=[sha(v)for v in pictures],request=req['request_id'],file=f.name)
  records.append(record)
  shutil.copyfile(f,out/(k+'.png'))
 save(w/'check.json',dict(choice=chosen,photos=records))
 html=(w/'card.html').read_text(encoding='utf8')
 tags={k:t[0]for k,t in tasks.items()}
 if (w/'names.json').exists():tags.update(read(w/'names.json'))
 (out/'index.html').write_text(html.replace('%%TAGS%%',json.dumps(tags,ensure_ascii=False)),encoding='utf8')
 render(out)
 with zipfile.ZipFile(out/'LY40-LY31.zip','w')as z:
  for f in out.iterdir():
   if f.suffix in ('.jpg','.png','.html'):z.write(f,f.name)
 with zipfile.ZipFile(out/'LY40-LY31.zip')as z:
  assert len(z.namelist())==22 and not z.testzip()
  for f in z.namelist():assert z.read(f)==(out/f).read_bytes()
 if 'draft' not in sys.argv:
  for place in (dest,web):
   place.mkdir(exist_ok=True,parents=True)
   for f in out.iterdir():
    if not (place/f.name).exists()or sha(place/f.name)!=sha(f):shutil.copyfile(f,place/f.name)
    assert sha(place/f.name)==sha(f)
if __name__=='__main__':
 if 'qc' in sys.argv:qc(sys.argv[2:])
 else:build()
