from pass6 import *
from release5 import compact5
def publish(k):
 w=dat(k);receipt=read(w/'review.json');track=read(w/'pass.json');sig=sha(json6(k))
 assert receipt['sheet']==sig==track['hash']and receipt['report']['conclusion'].strip('*').startswith('通过')
 for sid in sid6(k):
  d=target(k,sid);f=d/'audio_preview.json';x=json6(k,sid);m=sid==main6(k);stampfile=(w/'offline'/d.name/'results.json'if m else w/'offline'/sid/'checked_final.json');rec=read(stampfile)
  assert sha(x)==rec['sheet']and sha(d/'review.zip')==rec['zip' if m else 'sha']
  if f.exists():assert sha(f)==sha(x)
  else:shutil.copy2(x,f)
 for path in (cc,nav):
  doc=read(path);cnt=0
  for i in doc['scenePreviews']:
   if i['id']in sid6(k):
    assert i['audio']and i['part']==('ep%02d'%k)
    i['path']=rel(target(k,i['id']));cnt+=1
  assert cnt==len(sid6(k));compact5(path,doc)
 print('published',k,track,flush=True)
if __name__=='__main__':
 for k in map(int,sys.argv[1:]):publish(k)
 s=(b/'browse5.py').read_text('utf8').replace('from plan5 import *','from pass6 import *\nk6=int(sys.argv[1]);pages=sid6(k6);out=lambda sid:target(k6,sid);b=dat(k6)').replace("'s7-s16'","main6(k6)").replace("market_review.zip","review.zip")
 (b/'browse6.py').write_text(s,encoding='utf8')
