from make import *
from PIL import Image
import zipfile,shutil,re
pub=root/'ai_videos/xianjian_retake/episodes/ep01/previews/arc_v4_cast/linger7'
out=c/'赵灵儿表情对照第七轮'
def images():return [work/f'ZL{i}.png'for i in range(71,81)]
def view():
 for f in images():
  q=f.with_suffix('.jpg')
  if f.exists()and(not q.exists()or q.stat().st_mtime<f.stat().st_mtime):
   with Image.open(f)as im:
    im.verify();print(f.name,im.size,flush=True)
   subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-vf','scale=480:-2','-q:v','2',q],check=True)
def publish():
 files=images()
 digests={f.name:sha(f)for f in files}
 assert len(set(digests.values()))==10
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 events=[json.loads(v)for v in re.findall(r'```json\n(.*?)\n```',audit,re.S)if 'expressions_v11'in v]
 for f in files:
  ev=[x for x in events if Path(x['target'])==f][-2:]
  assert ev[0]['event']=='request' and ev[-1]['event']=='result' and ev[0]['request_id']==ev[-1]['request_id'] and ev[-1]['response']['returncode']==0,f
  assert [r['sha256'] for r in ev[0]['request']['references']]==[sha(portrait)]
  with Image.open(f)as im:
   assert im.width>=960 and abs(im.height-im.width)<=5
   im.verify()
 pub.mkdir(exist_ok=True,parents=True)
 for original,name in [(base,'ZL60.png'),(portrait,'base.png')]:
  shutil.copyfile(original,pub/name)
 for f in files:
  shutil.copyfile(f,pub/f.name)
  assert sha(pub/f.name)==digests[f.name]
 with zipfile.ZipFile(pub/'linger.zip','w',zipfile.ZIP_STORED)as z:
  for f,(t,*_)in zip(files,options):z.write(f,f.stem+'_'+options[int(f.stem[-2:])-71][1]+'_'+t+'.png')
 with zipfile.ZipFile(pub/'linger.zip')as z:
  assert len(z.namelist())==10 and not z.testzip()
  for filename,im in zip(z.namelist(),files):assert z.read(filename)==im.read_bytes()
 html=(work/'gallery.html').read_text(encoding='utf8').replace('DATA',json.dumps([x[:2]for x in options],ensure_ascii=False))
 (pub/'index.html').write_text(html,encoding='utf8')
 (work/'hashes.json').write_text(json.dumps(digests,indent=1),encoding='utf8')
 print('Published',pub)
if __name__=='__main__':
 view()
 if 'go' in sys.argv:publish()
