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
q=d/'previews/local_ep03_s8_five104c';z=read(q/'audio_preview.json')
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--autoplay-policy=no-user-gesture-required'])
 pg=br.new_page();pg.set_default_timeout(60000)
 u='http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep03_s8'
 pg.goto(u);pg.wait_for_function("()=>document.querySelector('main')?.innerText.includes('伸手试路')")
 s=pg.locator('main').inner_text();print(u,s[-470:],s.find('伸手试路'),flush=True)
 print([t for t in s.splitlines() if '通过' in t or '试路' in t or '桃林里' in t][-14:],flush=True)
 pg.close();br.close()

