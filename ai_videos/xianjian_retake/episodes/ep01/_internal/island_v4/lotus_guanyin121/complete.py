"""Check only the two original recordings. Keep the public cut if a check fails."""
from core import *
import time,re
def run(name,*args):
 subprocess.run([sys.executable,str(H/name),*args],check=True)
def readtext(tag):
 x=read(H/(tag+'-asr.json'))['actual_transcription']
 return re.sub('[^一-鿿]','',x['text'])
def ready(tag):
 return any(f.suffix in {'.wav','.mp3','.m4a'}for f in (H/tag).glob('*'))
def cue(name,lo,hi,expected):
 cut=H/(name+'.wav')
 subprocess.run(['ffmpeg','-v','error','-y','-ss',str(lo),'-i',str(H/'review.mp4'),'-t',str(hi-lo),'-ar','24000','-ac','1',str(cut)],check=True)
 if not (H/(name+'-asr.json')).exists():run('hear.py',name)
 assert read(H/(name+'-asr.json'))['source_sha256']==sha(cut)
 assert readtext(name)==expected,(name,readtext(name))
def publish(before):
 run('mixer.py')
 changed=read(H/'sound.json')
 if not changed['lines']:sys.exit('unconfirmed lines, leaving public edit unchanged')
 recorded=set(q['line']for q in changed['lines'])
 tag='r'+''.join(map(str,sorted(recorded)))
 if 0 in recorded:cue(tag+'seed',57,70.4,'这么大的雪莲子留着给婶婶')
 if 2 in recorded:
  cue(tag+'shrine',86,102,'菩萨恕罪差点砸错了')
  cue(tag+'return',149,161,'对了进来时那座石台')
 run('check_pair.py')
 assert read(H/'check.json')['sameAudio']!=before['audio']
 assert sha(U/'preview.json')==before['manifest']
 assert sha(H/'metadata.json')==before['graph']
 assert read(H/'browser.json')['master']==read(U/'preview.json')['sha256']
 run('deliver.py','offline')
 subprocess.run([sys.executable,'tools/preview_handoff.py',str(U),'--spatial'],check=True)
 run('watch.py')
 run('checkweb.py')
 print('New audio verified',tag,flush=True)
def guard():
 return dict(manifest=sha(U/'preview.json'),graph=sha(H/'metadata.json'),audio=read(H/'check.json')['sameAudio'])
before=guard()
for i in range(int(sys.argv[1])+1):
 print(time.strftime('%H:%M:%S'),flush=True)
 try:run('status.py')
 except Exception as e:print(type(e).__name__,flush=True)
 changed=False
 for tag in ['shrine','pickup']:
  if ready(tag) and not (H/(tag+'-asr.json')).exists():
   run('hear.py',tag)
   changed=True
 if changed:
  assert before==guard()
  publish(before)
  before=guard()
 if all(ready(t) or read(H/(t+'state.json'))['state']not in ('running','queued','pending','completed')for t in ['shrine','pickup']):break
 if i<int(sys.argv[1]):time.sleep(60)
print('Check window closed. Missing speech',read(H/'sound.json')['subtitles'],flush=True)
