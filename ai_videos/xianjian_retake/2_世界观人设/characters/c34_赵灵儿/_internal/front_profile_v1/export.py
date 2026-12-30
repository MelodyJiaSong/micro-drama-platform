from make import *
from playwright.sync_api import sync_playwright
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','2','-filter_threads','2',*map(str,args)],check=True)
def src(k):
 selected=read(w/'select.json') if (w/'select.json').exists() else {}
 return w/(selected.get(k,k)+'.png')
def qc(keys):
 for k in keys:
  f=src(k)
  assert f.is_file(),f
  with Image.open(f)as im:print(k,im.size)
  ff('-i',f,'-vf','scale=840:-2','-frames:v',1,'-q:v',1,w/(k+'.jpg'))
def build():
 out=w/'pack';out.mkdir(exist_ok=True)
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 ev=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'front_profile_v1'in v]
 rec=[];used=set()
 for i in range(41,51):
  k=key(i);f=src(k)
  assert f.exists(),k
  digest=sha(f)
  assert digest not in used
  used.add(digest)
  with Image.open(f)as im:
   im.verify();print(k,im.size)
   assert im.format=='PNG' and im.width>=1300 and im.width>im.height
  req,res=[r for r in ev if Path(r['target'])==f and r['operation']=='image_gen'][-2:]
  assert req['event']=='request'and res['event']=='result'and res['request_id']==req['request_id'] and res['response']['returncode']==0
  assert [a['sha256']for a in req['request']['references']]==[sha(original)]
  rec.append(dict(id=k,size=list(im.size),image=digest,source=sha(original),request=req['request_id'],file=f.name))
  shutil.copyfile(f,out/(k+'.png'))
 save(w/'check.json',dict(photos=rec,selection=False))
 shutil.copyfile(original,out/'source.png')
 for k in ('A01','A04','A05'):
  shutil.copyfile(prev/(k+'.png'),out/(k+'.png'))
 html=(w/'index.html').read_text(encoding='utf8')
 (out/'index.html').write_text(html,encoding='utf8')
 with sync_playwright()as rt:
  br=rt.chromium.launch(channel='chrome',headless=True)
  pg=br.new_page(viewport=dict(width=1440,height=800),device_scale_factor=2)
  for idx,label in enumerate(['overview','front','left','right']):
   pg.goto((out/'index.html').as_uri()+f'?all&angle={idx}')
   pg.evaluate('Promise.all([...document.querySelectorAll("main img")].map(im=>im.decode()))')
   pg.locator('main').screenshot(path=str(out/(label+'.jpg')),quality=96)
   if idx:ff('-i',out/(label+'.jpg'),'-vf','scale=820:-2','-q:v',1,w/(label+'.jpg'))
  br.close()
 ff('-i',out/'overview.jpg','-vf','scale=860:-2','-q:v',1,w/'poster.jpg')
 with zipfile.ZipFile(out/'LY41-50.zip','w')as z:
  for i in range(41,51):z.write(out/(key(i)+'.png'),key(i)+'.png')
 with zipfile.ZipFile(out/'LY41-50.zip')as z:
  assert len(z.namelist())==10 and not z.testzip()
  for f in z.namelist():assert z.read(f)==(out/f).read_bytes()
 if 'draft' not in sys.argv:
  for place in (dest,web):
   place.mkdir(exist_ok=True,parents=True)
   for f in out.iterdir():
    if not (place/f.name).exists()or sha(place/f.name)!=sha(f):shutil.copyfile(f,place/f.name)
    assert sha(f)==sha(place/f.name)
if __name__=='__main__':
 if 'qc' in sys.argv:qc(sys.argv[2:])
 else:build()
