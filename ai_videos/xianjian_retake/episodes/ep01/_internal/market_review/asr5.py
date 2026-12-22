from plan5 import *
from common_s import invoke,RequestLog,MediaClient
from difflib import SequenceMatcher
from screen import ffcmd
from pathlib import Path
o=read(dest/'s7-s16.json');target=root/o['audio'];tag='market_'+sha(target)[:10]
folder=b/'speech';folder.mkdir(exist_ok=True)
src=folder/(tag+'.mp3');receipt=folder/(tag+'_request.json');result=folder/(tag+'.json')
if not receipt.exists():
 ffcmd('-y','-i',target,'-ar','16000','-ac','1','-b:a','64k',src)
 args=['transcribe','--audio',str(src),'--out',str(result),'--authorization','用户要求验证第二集十场有声分镜，远程核对59句，供内部审看。']
 save(receipt,dict(time=stamp(),audio=sha(target),asr_source=sha(src),source=rel(target)))
 invoke('creation transcribe',dict(argv=args,original=rel(target),source=RequestLog.file(src),target=rel(result)),lambda:MediaClient().provider_cli('creation',args))
resp=read(result)
assert resp['http_status']==200 and resp['source_sha256']==sha(src)==read(receipt)['asr_source']and sha(target)==read(receipt)['audio']
def hz(s):return re.sub('[^一-龥]','',s.replace('25','二十五'))
tr=resp['actual_transcription'];t=hz(''.join(v['text']for v in o['cues']));s=hz(tr['text'])
comp=SequenceMatcher(None,t,s,autojunk=False);changes=[(t[i:j],s[a:y])for tag,i,j,a,y in comp.get_opcodes()if tag!='equal']
print(comp.ratio(),str(changes)[:508],flush=True)
rec={}
for n in ns:
 key='s'+str(n);x=[c for c in o['cues']if c['chapter']==key];st=next(i['t']for i in o['chapters']if i['id']==key);end=st+read(dest/(key+'.json'))['duration']
 actual=hz(''.join(i['text']for i in tr['words'] if st<=(i['start']+i['end'])/2<end))
 expected=hz(''.join(i['text']for i in x));rec[key]=dict(ratio=SequenceMatcher(None,expected,actual,autojunk=False).ratio(),expected=expected,heard=actual)
 print(key,round(rec[key]['ratio'],3))
save(b/'asr.json',dict(audio=sha(target),transcript=rel(result),ratio=comp.ratio(),changes=changes,scenes=rec))

