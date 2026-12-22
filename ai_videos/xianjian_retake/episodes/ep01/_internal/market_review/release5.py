from plan5 import *
def compact5(path,doc):
 t=path.with_suffix('.tmp.'+uuid.uuid4().hex)
 t.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 t.replace(path)
def publish():
 state=read(b/'check5.json')['entries']
 assert set(state)==set(pages)
 for sid in pages:
  old=dest/(sid+'.json');j=out(sid)/'audio_preview.json';sig=state[sid]
  assert sha(old)==sig['sheet']and sha(root/read(old)['audio'])==sig['audio']and sha(out(sid)/'market_review.zip')==sig['zip']
  if j.exists():assert sha(j)==sig['sheet']
  else:
   f=j.with_suffix('.tmp');shutil.copy2(old,f);f.replace(j)
 for path in (cc,nav):
  doc=read(path);cnt=0
  for x in doc['scenePreviews']:
   sid=x['id']
   if sid in pages:
    assert x['part']=='ep02'and x['audio']and (x['path'].endswith('/x48_review_'+sid.replace('-','_')) or x['path']==rel(out(sid)) or x['path']==next(q['path']for q in read(backup(path))['scenePreviews']if q['id']==sid))
    x['path']=rel(out(sid));cnt+=1
  assert cnt==11
  compact5(path,doc)
 f=ep/'README.md';data=f.read_bytes();orig=data
 data=data.replace(b'x48_review_s7_s16&audio=1',b'ep02_market_s7_s16&audio=1').replace('S7–S16 | 04:48 | 从街坊闲话到离开早市的动机'.encode(),'S7–S16 | 05:04 | 替婶婶买虾，从井边听闻仙丹到码头许诺'.encode())
 assert b'ep02_market_s7_s16&audio=1'in data and 'S7–S16 | 05:04'.encode()in data
 if orig!=data:f.write_bytes(data)
 for path in (cc,nav):
  doc=read(path)
  assert [x for x in doc['scenePreviews']if x['id']not in pages]==[x for x in read(backup(path))['scenePreviews']if x['id']not in pages]
  for x in doc['scenePreviews']:
   if x['id']in pages:assert sha(root/x['path']/'audio_preview.json')==state[x['id']]['sheet']
 print('11 ready',stamp())
if __name__=='__main__':publish()
