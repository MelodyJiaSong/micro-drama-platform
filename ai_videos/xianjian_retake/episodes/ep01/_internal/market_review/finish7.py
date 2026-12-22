from publish7 import *
c=ProductionChecklist()
initial=read(w7/'ready.json')
assert initial==c.load(drama)
for f in [w6/'browser1.json',w6/'browser2.json']:
 assert not read(f)['errors']
assert len(read(b/'nav_horizon.json'))==28
q=read(nav);assert q['sceneCuts']==read(cc)['sceneCuts']
for k in (1,2):
 d=directory(k);p=read(d/'preview.json');assert sha(root/p['video'])==p['sha256']==read((w6 if k==1 else cut)/'screen.json')['movie']
 assert all((root/i['image']).is_file()for i in p['items'])
for k in (3,4,5):
 pages=read(dat(k)/'webchecked.json')
 assert not pages['errors']
 for sid in sid6(k):
  assert sha(target(k,sid)/'audio_preview.json')==pages['pages'][sid]['signature']==sha(json6(k,sid))
  assert any(x['id']==sid and x['path']==rel(target(k,sid))for x in q['scenePreviews'])
print('all media ok',flush=True)
c.gate(ep)
assert initial==c.load(drama)
print('initial gate ok',flush=True)
pre={f:f.read_bytes() for f in (drama/'README.md',ep/'README.md')}
for f,d in pre.items():
 path=w7/('before_publish_'+('series'if f==drama/'README.md'else'episode')+'.md')
 if not path.exists():path.write_bytes(d)
docs()
assert pre[drama/'README.md'].split('## Vision'.encode(),1)[1]==(drama/'README.md').read_bytes().split('## Vision'.encode(),1)[1]
for f in pre:
 assert b'ep01_threshold_cut' in f.read_bytes()and b'ep02_market_cut'in f.read_bytes()
after=c.snapshot(drama);old=initial['source_snapshot']
diff={z for z in set(old)|set(after) if old.get(z)!=after.get(z)}
assert diff==set(map(rel,pre)),diff
assert all(sha(root/p)==h for p,h in initial['inputs'].items())
for key,item in initial['items'].items():
 for name,h in item['evidence'].items():
  assert sha(root/name)==h or (key=='vision'and name==rel(drama/'README.md'))
save(w7/'index_only.json',dict(inputs=sha(w7/'ready.json'),after={key:after[key]for key in diff},at=stamp(),why='仅更新审片索引与预览说明，内容输入、分镜、声音、上传物和原审核凭证均未改动。沿用原有听审和出片范围，不增加提交。'))
c.bind(drama,list(initial['inputs']))
for key,item in initial['items'].items():
 if key=='vision':c.complete(drama,key,[*item['evidence'],rel(w7/'index_only.json')],'Codex · 交片复核',item['note']+'剧目入口更新，观众体验目标未变。')
 else:c.complete(drama,key,list(item['evidence']),item['by'],item['note'])
 print('verified',key,flush=True)
c.gate(ep);print('verified',stamp())
