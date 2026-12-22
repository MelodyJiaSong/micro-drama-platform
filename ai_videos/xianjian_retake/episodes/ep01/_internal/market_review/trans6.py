from pass6 import *
from common_s import invoke,RequestLog,MediaClient
from difflib import SequenceMatcher
def trans(k,o,target,label):
 tag='passage_'+sha(target)[:10];folder=a/'speech'
 src=folder/(tag+'.mp3');receipt=folder/(tag+'_request.json');result=folder/(tag+'.json')
 if not receipt.exists():
  ffcmd('-y','-i',target,'-ar','16000','-ac','1','-b:a','64k',src)
  args=['transcribe','--audio',str(src),'--out',str(result),'--authorization',f'用户要求验收后续预览，核对第{k}集对白，仅用于内部审看。']
  save(receipt,dict(time=stamp(),audio=sha(target),asr_source=sha(src),source=rel(target)))
  invoke('creation transcribe',dict(argv=args,original=rel(target),source=RequestLog.file(src),target=rel(result)),lambda:MediaClient().provider_cli('creation',args))
 resp=read(result)
 assert resp['http_status']==200 and resp['source_sha256']==sha(src)==read(receipt)['asr_source']and sha(target)==read(receipt)['audio']
 def hz(s):return re.sub('[^一-龥]','',s.replace('25','二十五').replace('12','十二').replace('200','二百'))
 tr=resp['actual_transcription'];t=hz(''.join(v['text']for v in o['cues']if '字幕' not in v['who']));s=hz(tr['text'])
 comp=SequenceMatcher(None,t,s,autojunk=False);changes=[(t[i:j],s[a:y])for tag,i,j,a,y in comp.get_opcodes()if tag!='equal']
 print(k,round(comp.ratio(),4),str(changes)[:451],flush=True)
 rec={}
 for j,h in enumerate(o['chapters']):
  key=h['id'];st=h['t'];end=o['chapters'][j+1]['t']if j<len(o['chapters'])-1 else o['duration'];x=[c for c in o['cues']if c['chapter']==key and '字幕'not in c['who']]
  actual=hz(''.join(i['text']for i in tr['words'] if st<=(i['start']+i['end'])/2<end))
  expected=hz(''.join(i['text']for i in x));rec[key]=dict(ratio=SequenceMatcher(None,expected,actual,autojunk=False).ratio(),expected=expected,heard=actual)
 save(dat(k)/(label+'.json'),dict(audio=sha(target),transcript=rel(result),ratio=comp.ratio(),changes=changes,scenes=rec))
if __name__=='__main__':
 for k in map(int,sys.argv[2:]):
  try:
   o=original(k)if sys.argv[1]=='source' else read(json6(k))
   trans(k,o,root/o['audio'],sys.argv[1])
  except Exception as ex:print('transcribe',k,str(ex)[:246],flush=True)
