from recap import *
def snapshot():
 ep=sr.Episode(d.name,e.name)
 return dict(binding=ep.binding,pending=[j['id']for j in ep.pending],scenes=[u.key[-1]for u in ep.related])

def record(c):return sr.Scene(d.name,e.name,c)
entries=meta
assert len([z for t in meta.values()for z in t['issues']])==34
assert all(z['state']=='noted'for t in meta.values()for z in t['issues'])
assert read(u/'screen.json')['sha']==cut['sha256'] and read(u/'screen.json')['ended']
assert read(u/'http.json')['errors']==[]
receipt=dict(before=snapshot(),scenes={})
assert receipt['before']['scenes']==['s34','s35','s36','s37']
for c,entry in entries.items():
 st=record(c);file=u/(c+'.json');write(file,entry)
 n0={'s34':4,'s35':2,'s36':1,'s37':1}[c]
 if len(st.rounds)==n0:
  sp.run([sys.executable,'tools/scene_review.py','append',d.name,e.name,c,str(file)],check=True)
 st=record(c);cur=st.rounds[-1];assert len(st.rounds)==n0+1 and cur['title']==entry['title']
 assert cur['after']['sha256']==read(p/entry['after']/'preview.json')['sha256'] and cur['storyboard']['sha256']==read(p/entry['storyboard']/'audio_preview.json')['sha256']
 archive=e/'_internal/scene_reviews'/c/f'{n0+1:04}.json'
 receipt['scenes'][c]=dict(url='http://127.0.0.1:8766'+st.url,archive=archive.as_posix(),sha=sha(archive),codes=[st.codes[j['id']]for j in entry['issues']])
receipt['after']=snapshot();assert receipt['before']==receipt['after']
write(u/'scene-links.json',receipt);print(receipt['scenes'],len(receipt['after']['pending']))
