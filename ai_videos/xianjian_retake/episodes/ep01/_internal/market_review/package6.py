from pass6 import *
def package(k):
 w=dat(k);p=json6(k);q=read(p);receipt=read(w/'review.json');assert receipt['sheet']==sha(p)
 assert receipt['report']['conclusion'].strip('*').startswith('通过'),receipt['report']['conclusion'][:120]
 assert sha(root/receipt['report']['evidence'])==receipt['report']['source']
 key=main6(k);orig=original(k);base=root/orig['audio']
 sound=root/q['audio']
 if (w/'alternate.m4a').exists():base=w/'alternate.m4a'
 shutil.copy2(base,sound);assert sha(base)==sha(sound)
 rv=read(w/('new.json'if (w/'alternate.m4a').exists()else 'source.json'));assert rv['audio']==sha(sound)
 shown=set();pics=set()
 for sid in sid6(k):
  ss=read(json6(k,sid));t=0
  if sid!=key:
   n=int(sid[1:]);sub=section(q,n,n)
   for k0 in ['items','cues','chapters','duration']:assert sub[k0]==ss[k0],(k0,n)
   start=next(ch['t']for ch in q['chapters']if ch['id']==sid)
   ffcmd('-y','-ss',start,'-i',sound,'-t',ss['duration'],'-vn','-c:a','aac','-b:a','224k','-movflags','+faststart',root/ss['audio'])
  assert abs(float(probe(root/ss['audio'])['streams'][0]['duration'])-ss['duration'])<.055
  for i in ss['items']:
   assert abs(i['t']-t)<.001 and i['end']>i['t']and abs(i['frames'][0]['t']-t)<.001 and i['image']==i['frames'][0]['image'],(sid,i['shot'],t)
   t=i['end'];prev=-1
   for f in i['frames']:
    assert f['referenceUse']=='review-only' and prev<f['t']<t
    shown.update([f['image'],f['original']]);prev=f['t']
   pics.update(v['path']for v in i['referencePacks'][0]['images'])
  assert abs(ss['duration']-t)<.001
  prev=-1
  for v in ss['cues']:
   assert v['t']>=prev-.001 and v['end']>v['t'] and v['end']<=t+.001,(sid,v)
   prev=v['end']
 for x in shown|pics:
  with Image.open(root/x)as im:im.verify()
 deny={finger(root/x)for x in shown}|set(read(reg)['review'])
 dirty=[x for x in pics if finger(root/x)in deny];assert not dirty,dirty
 save(w/'pass.json',dict(at=stamp(),hash=sha(p),duration=q['duration'],refs=len(pics),stills=len(ordered(q)),voices=len(q['cues']),asr=rv['ratio']))
 print('passed',k,len(shown),len(pics),flush=True)
 for job in ['twins6','parts6']:subprocess.run([sys.executable,'-u',str(b/(job+'.py')),str(k)],check=True)
 print('complete',k,stamp())
if __name__=='__main__':
 for k in map(int,sys.argv[1:]):package(k)
