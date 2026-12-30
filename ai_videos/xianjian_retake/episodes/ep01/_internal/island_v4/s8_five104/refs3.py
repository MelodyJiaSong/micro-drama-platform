from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_five104';old=d/'previews/local_ep03_s8'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
q.mkdir(exist_ok=True)
z=read(old/'audio_preview.json')
assert sha(old/'audio_preview.json')=='b691ee82e95d77754c9e0dae6e00af6ff83ab65f5670078cdb04623fae35fc26'
from playwright.sync_api import sync_playwright
w=w/'r3'
rows=read(w/'layouts/ep03_s8/projection.json')
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome',args=['--allow-file-access-from-files','--force-color-profile=srgb'])
 pg=br.new_page();pg.goto((a/'viewport.html').resolve().as_uri())
 for j,r in enumerate(rows,1):
  dest=w/r['id'];dest.mkdir(exist_ok=True)
  data=pg.evaluate((w/'frame.js').read_text('utf-8-sig'),dict(**r,src=Path(r['source']).resolve().as_uri()))
  for k,v in data.items():
   f=dest/(k+('.png' if k in ('overhead','audit') else '.jpg'))
   f.write_bytes(base64.b64decode(v))
   print(j,k,sha(f)[:12],end=' ')
  print()
 br.close()
for k in ['blocking.jpg','overhead.png','plate.jpg']:
 sp.run(['ffmpeg','-v','error','-y','-start_number','1','-i',w/'st%d'/k,'-vf','scale=308:-2,tile=3x2','-frames:v','1',w/('check'+k)],check=True)


