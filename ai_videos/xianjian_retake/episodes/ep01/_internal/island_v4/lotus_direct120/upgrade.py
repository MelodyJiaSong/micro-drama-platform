from pathlib import Path
J=Path(__file__).parent;H=J.parent/'lotus_seed119'
def get(f):return(H/f).read_text('utf8')
def put(f,s):(J/f).write_text(s,'utf8')
s=get("complete.py").replace("read(H/'request.json')","read(H.parent/'lotus_seed119'/'request.json')").replace("ep03_lotus_seed119","ep03_lotus_direct120")
s=s[:s.index("assert before['sha256']")]+"""assert before['sha256']==read(H/'browser.json')['master']
assert len(before['items'])==91
"""+s[s.index('def recorded():'):]
s=s.replace("run('mix.py')","run('clean.py')\nrun('mix.py')").replace("=='这么大的雪莲子留着给婶婶咦空的怎么又绕回来了'","=='这么大的雪莲子留着给婶婶'").replace("assert read(H/'check.json')['sameAudio']!= 'SHA256=26e0e49144f6afb6bb058bfbf849624525b4582a52312ecb51259c4a48d8c8fb'","assert read(H/'check.json')['sameAudio']!=read(H/'pre-speech.json')['sameAudio']")
put("complete.py",s)
s=get('mix.py').replace("src=V/'_internal/mix.m4a'","src=H/'mix.m4a'").replace("parts,[61.058,62.84,69.184],[1.647,1.87,1.473]","parts[:2],[61.058,62.84],[1.647,1.87]").replace("f=H/'mix.m4a'","f=H/'voiced.m4a'").replace("read(H/'request.json')","read(H.parent/'lotus_seed119'/'request.json')").replace("target=float(np.clip(rms(y[idx(71.965):idx(72.91)]),-21,-17))","target=-19.6").replace("idx(73.65)","idx(70.4)")
put("mix.py",s)
s=get('core.py')
s="from core import *\n"+s[s.index('def encode():'):s.index('def stills():')].replace("src=V/'_internal/mix.m4a'","src=H/'mix.m4a'\n (H/'clean').mkdir(exist_ok=True)").replace("write(H/'sound.json'","write(H/'unvoiced.json'").replace("str(H/'review.mp4')","str(H/'clean/review.mp4')").replace("str(H/'paired.mp4')","str(H/'clean/paired.mp4')")+"\nencode()\n"
put("clean.py",s)
