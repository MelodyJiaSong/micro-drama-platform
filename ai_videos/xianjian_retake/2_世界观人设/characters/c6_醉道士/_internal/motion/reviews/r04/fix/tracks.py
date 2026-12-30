from basis import *
ma=m/'checks/v009/reopen.json'
author=js(ma)
assert author['archive']==sha(v9)
directory=m/'takes/v009_clean'
old=m/'takes/v008_clean'
extra=m/'takes/r04_open9'
meta={'archive':sha(v9),'check':sha(ma),'tracks':{},'own':{}}
rowsTotal=0
for cue,data in author['entries'].items():
 d9=directory/cue;d8=old/cue
 p=d9/'adjustments.csv';parsed=rows(p)
 assert len(parsed)==data['frames']
 rowsTotal+=len(parsed)
 assert all(p0['zeroEdit']=='pass' and p0['outsideWindow']=='pass' and p0['gazeOnly']=='pass' and
     0<=float(p0['right'])<=.0591 and 0<=float(p0['left'])<=.0591 and 0<=float(p0['rightHalf'])<=.02957 and 0<=float(p0['leftHalf'])<=.02957 for p0 in parsed)
 rec=meta['tracks'][cue]={'frames':len(parsed),'same':{},'sha':{}}
 for n,expected in data['compared'].items():
  rec['sha'][n]=sha(d9/n)
  assert rec['sha'][n]==expected,(cue,n)
  if (d8/n).is_file():rec['same'][n]=rec['sha'][n]==sha(d8/n)
  else:rec['same'][n]=None
 assert sha(d9/'verify.ok')==data['passed']
 if cue in ('k6002','k6003','a612'):
  record=meta['own'][cue]={}
  for n,want in rec['sha'].items():
   record[n]=sha(extra/cue/n)
   assert record[n]==want
  record['preview']=read(extra/cue/'edit-trace/preview.txt')
  assert record['preview']==read(d9/'edit-trace/preview.txt')
 print(cue,len(parsed),'old changes',[(k,h0) for k,h0 in rec['same'].items() if h0!=True],flush=True)
assert len(meta['tracks'])==21 and rowsTotal==6252
for d in [directory,extra]:
 log=next(d.glob('*.log'))
 if d==directory:assert sha(log)==author['log']
 assert 'C6 FINISH verify' in read(log)
 meta[rel(log)]=sha(log)
put(x/'tracks.json',meta)
print('total',rowsTotal,len(meta['tracks']),len(meta['own']),sha(x/'tracks.json'))

