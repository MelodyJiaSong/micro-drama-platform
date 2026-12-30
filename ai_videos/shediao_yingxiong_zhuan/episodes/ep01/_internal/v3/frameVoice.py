"""第一集声音版。仅投影已录成且选用的改词，保留原三剪、机审结果和全部未入选源。"""
from voiceSupervisor import *
def editorial():
 sel=ordering(selections())
 delta={}
 for id,conf in sel.items():
  f=K/conf['take']/'slate.json'
  if not f.is_file():continue
  data=get(f);assert data['request_id']==get(f.with_name('request.json'))['request_id'] and id in data['cues']
  z=data.get('changed_lines',{})
  if id in z:
   assert (f.parent/'actual.json').is_file() and (C/'qc'/('record'+conf['take'])/'scribe.json').is_file()
   delta[id]=dict(was=next(x['words']for x in get(C/'sessions.json')['planned']if x['id']==id),now=z[id],reason=data['decision'],take=conf['take'],slate=sha(f))
   lines[id].update(words=z[id],characters=len(unpunct(z[id])))
 return delta
def synchronize(h):
 delta=editorial()
 need={m['take']for a,m in ordering(selections()).items()if a in delta}
 for k in need:
  p=Z/(k+'.json')
  if p.exists():assert get(p)==retake(k)
  else:scan([k],True)
 scan_pending()
 bind=dict(notes=sha(V/'supervision.json'),plan=sha(C/'sessions.json'),scripts={k:sha(V/(k+'.py'))for k in ['frameVoice','voiceSupervisor','conformVoice','conformLive','placeVoice']},changes=delta,lines=pl)
 name=C/h/'projection.json'
 if name.exists():assert get(name)==bind
 else:dump(name,bind)
 walk(h)
if __name__=='__main__':synchronize(sys.argv[1])
