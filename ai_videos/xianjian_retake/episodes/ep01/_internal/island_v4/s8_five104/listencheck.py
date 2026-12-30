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
p=d/'previews/ep03_listen104';z=read(p/'audio_preview.json')
url='http://127.0.0.1:8766/episode-preview?path='+p.as_posix()+'&audio=1&v='+z['sha256'][:12]
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--autoplay-policy=no-user-gesture-required'])
 page=br.new_page()
 for suffix in ['&scene=s8&shot=st1','']:
  page.goto(url+suffix)
  v=page.locator('.ep-player audio').first;v.wait_for(state='attached')
  page.wait_for_function('v=>v.readyState>1',arg=v.element_handle())
  page.wait_for_timeout(750)
  print(url+suffix,v.evaluate('v=>[v.currentTime,v.duration,v.currentSrc]'),flush=True)
  if suffix:continue
  for ch in z['chapters']:
   j=next(j for j,x in enumerate(z['items']) if x['chapter']==ch['id'])
   page.locator('.ep-seg').nth(j).click();page.wait_for_timeout(230)
   assert abs(v.evaluate('v=>v.currentTime')-ch['t'])<.65
  v.evaluate('v=>{v.currentTime=0;v.playbackRate=12;return v.play()}')
  page.wait_for_function('v=>v.ended',arg=v.element_handle(),timeout=55000)
  print('all chapters + playback ended')
 br.close()
