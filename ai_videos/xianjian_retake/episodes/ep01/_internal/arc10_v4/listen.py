from see_cast import *
from difflib import SequenceMatcher
folder=w/'listen';folder.mkdir(exist_ok=True)
def transcribe(target,tag):
 src=folder/(tag+'.mp3');ticket=folder/(tag+'_request.json');result=folder/(tag+'.json')
 if not ticket.exists():
  ff('-i',target,'-ar',16000,'-ac',1,'-b:a','64k',src)
  args=['transcribe','--audio',str(src),'--out',str(result),'--authorization','用户要求仔细验证十集预览配音、说话人与台词。仅对项目音轨远程转写核查。']
  save(ticket,dict(audio=sha(target),asr_source=sha(src)))
  call('creation transcribe',dict(argv=args,original=str(target),source=RequestLog.file(src),target=str(result)),lambda:MediaClient().provider_cli('creation',args))
 if not result.exists() and tag=='mix_2_80f9891cbc':
  assert read(ticket)['asr_source']==sha(src)
  args=['transcribe','--audio',str(src),'--out',str(result),'--authorization','EP02 混音核对，首次连接超时，原音频重查。']
  call('creation transcribe after confirmed connection timeout',dict(argv=args,source=RequestLog.file(src),target=str(result)),lambda:MediaClient().provider_cli('creation',args))
 if not result.exists():return None
 resp=read(result)
 assert resp['http_status']==200 and resp['source_sha256']==sha(src)==read(ticket)['asr_source'] and sha(target)==read(ticket)['audio']
 return resp['actual_transcription']
def hz(s):return re.sub('[^一-龥]','',s)
def audit(n):
 a=read(p/f'ep{n:02}_arc_v3/audio_preview.json')
 target=root/a['audio']
 tag=f'v3_{n}_{sha(target)[:10]}'
 tr=transcribe(target,tag)
 if not tr:return
 rec=[]
 for r in a['cues']:
  if int(r['chapter'][1:])>47 or r['who']=='破阵':continue
  actual=hz(''.join(i['text']for i in tr['words'] if r['t']-.45<=(i['start']+i['end'])/2<r['end']+.45))
  expected=hz(r['text'])
  ratio=SequenceMatcher(None,expected,actual,autojunk=False).ratio()
  rec.append([r['chapter'],r['shot'],r['who'],expected,actual,round(ratio,2)])
 save(folder/f'check{n}.json',rec)
 print(n,len(rec),len([r for r in rec if r[-1]<.4]),flush=True)
if __name__=='__main__':
 for n in [2,1,3,4]:
  try:audit(n)
  except Exception as e:print(n,str(e)[:145],flush=True)
