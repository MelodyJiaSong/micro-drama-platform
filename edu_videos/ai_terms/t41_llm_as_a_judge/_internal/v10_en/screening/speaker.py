import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[5]))
from tools import media_audio
from tools.character_dialogue import CharacterDialogueReview
from tools.hotspot_review_gate import HotspotReviewGate
import sys,json,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def lessons():
 n={}
 for k,line in enumerate((here/'lesson.txt').read_text('utf8').strip().splitlines(),1):
  i,title,text=line.split('|')
  i=int(i)
  n[i]=n.get(i,0)+1
  yield dict(k=k,i=i,j=n[i],title=title,text=text)
def prep():
 (here/'script.en.md').write_text('\n'.join(('## s'+str(s['i'])+' '+s['title']+'\n' if s['j']==1 else '')+f"- l{s['k']:02}: "+s['text'] for s in lessons()),'utf8')
def take(item):
 k,index=item
 voice=json.loads((here/'catalog.json').read_text('utf8'))['voices'][index]
 lid=f'l{k:02}'
 target=here/'audio'/str(index)/lid
 target.mkdir(exist_ok=True,parents=True)
 text=list(lessons())[k-1]['text']
 spec={'generation':{'model':'seed_audio_1.5'},'voice':{'voice_id':voice['id']},'items':[{'id':lid,'text':text,'seeds':[1]}]}
 m=target/'gen.json'
 if m.exists():assert json.loads(m.read_text('utf8'))==spec
 else:m.write_text(json.dumps(spec,ensure_ascii=False,indent=1),'utf8')
 try:media_audio.run_manifest(m,[])
 except Exception as e:
  (target/'err.log').write_text(str(e),'utf8')
  print(k,index,str(e)[:160],flush=True)
if __name__=='__main__':
 prep()
 HotspotReviewGate().check(here,'pre_audio')
 CharacterDialogueReview(here).require_pass()
 orig=media_audio.audio_request_id
 def stable(model,text,attempt,options,retry_of=None):
  if retry_of:raise RuntimeError('Review prior request '+retry_of)
  return orig(model,text,attempt,options)
 media_audio.audio_request_id=stable
 jobs=[(1,i) for i in [32,53,59]] if sys.argv[1]=='samples' else [(int(k),int(sys.argv[1])) for k in sys.argv[2:]]
 with ThreadPoolExecutor(4) as pool:list(pool.map(take,jobs))
