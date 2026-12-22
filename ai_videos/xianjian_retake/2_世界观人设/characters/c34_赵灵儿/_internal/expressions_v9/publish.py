from make import *
from pathlib import Path
import hashlib,shutil,zipfile
from PIL import Image
pub=root/'ai_videos/xianjian_retake/episodes/ep01/previews/arc_v4_cast/linger5'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def images():
 return [work/f'ZL{i}.png'for i in range(51,61)]
def view():
 for f in images():
  q=f.with_suffix('.jpg')
  if f.exists()and(not q.exists() or q.stat().st_mtime<f.stat().st_mtime):
   with Image.open(f)as im:
    im.verify();print(f.name,im.size,flush=True)
   subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-vf','scale=620:-2','-q:v','2',q],check=True)
def publish():
 files=images()
 digests={f.name:sha(f)for f in files}
 assert len(set(digests.values()))==10
 pub.mkdir(exist_ok=True,parents=True)
 for k,f in originals.items():shutil.copyfile(f,pub/f'base{k}.png')
 shutil.copyfile(costume,pub/'costume.png')
 for f in files:
  shutil.copyfile(f,pub/f.name)
  assert sha(pub/f.name)==digests[f.name]
 
 
 with zipfile.ZipFile(pub/'linger.zip','w',zipfile.ZIP_STORED)as z:
  for f,(title,*_)in zip(files,options):z.write(f,f.stem+'_'+title+'.png')
 with zipfile.ZipFile(pub/'linger.zip')as z:assert not z.testzip()and len(z.namelist())==10
 html=(work/'gallery.html').read_text(encoding='utf8').replace('NAMES',json.dumps([x[0]for x in options],ensure_ascii=False))
 html=html.replace('DESCRIPTIONS',json.dumps([x[1]for x in options],ensure_ascii=False))
 (pub/'index.html').write_text(html,encoding='utf8')
 (work/'hashes.json').write_text(json.dumps(digests,indent=1),encoding='utf8')
 print('Published',pub,flush=True)
if __name__=='__main__':
 view()
 if 'go'in sys.argv:publish()
