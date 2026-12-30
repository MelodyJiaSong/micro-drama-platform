from scout import *
sys.path.insert(0,str(R))
from tools import shot_pack as sp
W=I/'island_release'
def index(p):
 return {j['id']:j for s in rd(p)['content']['scenes'] for a in ['groups','shots']for j in s[a]}
prev=index(W/'round1/prompts.json')
assert sha(E/'prompts.json')==sha(W/'stage/prompts.json')
jobs,problem=sp.episode_problems(E);assert not problem
wanted=set(rd(W/'jobs.json'));changed=[]
for j in jobs:
 key=j['id']
 if key not in wanted or not prev.get(key) or j['text']==prev[key]['text']:continue
 assert not j.get('stale') and not sp.shot_problems(E,j) and not sp.model_problems(j,'seedance2.5'),key
 p=sp.shot_dir(E,j['scene'],key)/sp.PACK;man=p/sp.MANIFEST;txt=p/'prompt.txt'
 if not man.exists():continue
 m=rd(man)
 if m.get('prompt_sha256')!=sp.wanted(prev[key])['prompt_sha256']:continue
 assert j['refs']==prev[key]['refs'] and sp.state(p,prev[key])=='ok',key
 assert txt.read_text('utf-8').strip()==sp.filled(prev[key]['text'],j['refs']).strip(),key
 # Only the shooting text changed. Keep the original image and audio bytes; let the standard checker validate both fields.
 new=sp.wanted(j)
 before=rel(p)
 (W/'round1'/before).mkdir(exist_ok=True,parents=True)
 for f in [man,txt]:shutil.copy2(f,W/'round1'/before/f.name)
 m['prompt_sha256']=new['prompt_sha256']
 def atomic(path,t):
  tmp=path.with_suffix('.next');tmp.write_text(t,'utf-8',newline='\n');tmp.replace(path)
 atomic(txt,sp.filled(j['text'],j['refs'])+'\n')
 atomic(man,json.dumps(m,ensure_ascii=False,indent=2)+'\n')
 assert sp.state(p,j)=='ok'
 changed.append(key)
print('aligned',len(changed),flush=True)
