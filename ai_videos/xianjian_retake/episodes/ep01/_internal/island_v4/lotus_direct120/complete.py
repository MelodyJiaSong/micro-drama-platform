"""Retrieve this recording only. Require both line detection and a verified mix before publishing."""
from voice import *
import subprocess,time,re,shutil
def run(name,*args):
 subprocess.run([sys.executable,str(H/name),*args],check=True)
def heard(name):return re.sub(r'[^\u4e00-\u9fff]','',read(H/(name+'-asr.json'))['actual_transcription']['text'])
rq=read(H.parent/'lotus_seed119'/'request.json')
rid=rq['request_id']
doc=E/'previews/ep03_lotus_direct120/preview.json'
before=read(doc)
assert before['sha256']==read(H/'browser.json')['master']
assert len(before['items'])==91
def recorded():
 return any(p.suffix in ('.wav','.mp3','.m4a')for p in (H/'pickup').glob('*'))
limit=int(sys.argv[1]) if len(sys.argv)>1 else 0
for step in range(limit+1):
 if recorded():break
 print(time.strftime('%H:%M:%S'),flush=True)
 try:
  if fetch('pickup',rid):break
 except Exception as e:
  if step>=limit:raise
  print(type(e).__name__,flush=True)
 if read(H/'pickupstate.json')['state']not in ('running','queued','pending'):break
 if step<limit:time.sleep(60)
if not recorded():sys.exit('No recording returned for the original request. Review page unchanged.')
if '台词走位审看'not in before['title']:sys.exit('Review already updated')
run('hear.py','new')
assert heard('new')=='这么大的雪莲子留着给婶婶咦空的',heard('new')
run('clean.py')
run('mix.py')
run('hear.py','edit')
assert heard('edit')=='这么大的雪莲子留着给婶婶',heard('edit')
run('check_pair.py')
assert read(doc)==before
assert read(H/'watch.json')['sha']==before['sha256']
assert read(H/'browser.json')['master']==before['sha256']
assert read(H/'check.json')['master']==hashlib.sha256((H/'review.mp4').read_bytes()).hexdigest()
assert read(H/'check.json')['sameAudio']!=read(H/'pre-speech.json')['sameAudio']
run('deliver.py','offline')
subprocess.run([sys.executable,'tools/preview_handoff.py',str(doc.parent),'--spatial'],check=True)
run('watch.py')
run('checkweb.py')
print('Speech timing and both layers verified.',flush=True)
