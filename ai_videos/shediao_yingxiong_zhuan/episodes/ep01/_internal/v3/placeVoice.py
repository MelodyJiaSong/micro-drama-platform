"""仅从本集原始录音、服务端词级时间和剪辑台词生成待听切口。匹配和静音标尺都是剪辑辅助，不产生语音。"""
from ears import *
from collections import Counter
import difflib,os,re,functools
C=E/'cue/_internal/v3'
K=C/'record';Z=C/'takes';Z.mkdir(exist_ok=True)
schedule=get(C/'sessions.json');pl=schedule['planned'];lines={x['id']:x for x in pl}
sids={x['sid']:x for x in get(V/'timeline.json')}
T=(schedule['frames']*A)//24
assert set(lines)==set(x['id']for x in get(V/'voices.json'))
def unpunct(x):
 return ''.join(re.findall('[一-龥a-zA-Z0-9]',x))
def single_chars(data):
 seq=[]
 for word in data['words']:
  plain=unpunct(word['text'])
  for i,ch in enumerate(plain):
   width=(word['end']-word['start'])/len(plain)
   seq.append((ch,round(word['start']+i*width,5),round(word['start']+(i+1)*width,5)))
 return seq
def divs(truth,heard,stops):
 # align once across the whole recording to disambiguate intervening pauses and repeated Chinese names
 matcher=difflib.SequenceMatcher(None,truth,heard,autojunk=False)
 bounds=[0]
 for terminal in stops[:-1]:
  for kind,a,b,c,d in matcher.get_opcodes():
   if a<terminal<=b:
    bounds.append(int(round(c+(d-c)*(terminal-a)/(b-a))));break
 return bounds+[len(heard)]
def differences(expected,got):
 return ','.join(f'{expected[a:b]}/{got[c:d]}'for tag,a,b,c,d in difflib.SequenceMatcher(None,expected,got,autojunk=False).get_opcodes()if tag!='equal')
def retake(k):
 path=K/k;slate=get(path/'slate.json')
 req=get(path/'request.json')
 assert req['model']==slate['model']=='seed_audio_1.5'
 assert req['request_id']==slate['request_id']
 seg=[lines[j]for j in slate['cues']]
 assert all(x['options']==req['options']and x['recordAs']==slate['role']for x in seg)
 meta=get(path/'actual.json')[0]
 recording=R/meta['file'];assert sha(recording)==meta['sha256']
 f=C/'qc'/('record'+k)/'scribe.json'
 a=get(f)
 assert a['source_sha256']==meta['sha256']and a['http_status']==200
 data=a['actual_transcription']
 words=single_chars(data)
 hearing=''.join(r[0]for r in words)
 txt='';pos=[]
 for x in seg:txt+=unpunct(x['words']);pos.append(len(txt))
 b=divs(txt,hearing,pos)
 assert len(b)==len(seg)+1
 items=[]
 for t,x in enumerate(seg):
  o=unpunct(x['words']);got=hearing[b[t]:b[t+1]]
  spans=words[b[t]:b[t+1]];i=b[t];j=b[t+1]
  if not spans:
   items.append(dict(id=x['id'],diff=differences(o,got),usable=False));continue
  start,end=spans[0][1],spans[-1][2]
  prev=words[i-1][2] if i else .0;following=words[j][1] if j<len(words)else meta['duration']
  gap=np.array([b[1]-a[2]for a,b in zip(spans,spans[1:])])
  available=max(.001,(x['exit']-x['enter'])/24)
  scale=round((end-start)/available,3)
  reserve=round(float(np.sum(np.maximum(0,gap-.22))),3)
  items.append(dict(id=x['id'],diff=differences(o,got),usable=True,heard=got,open=start,shut=end,before=prev,after=following,chars=spans,duration=available,ratio=scale,pauses=reserve))
 return dict(take=k,slate=slate['slate'],speaker=slate['role'],source=meta,cast=sha(path/'slate.json'),transcript=sha(f),edits=items)
def scan(keys=None,show=False):
 out=[]
 for p in sorted(K.glob('*/slate.json')):
  k=p.parent.name
  if keys and k not in keys:continue
  if not (C/'qc'/('record'+k)/'scribe.json').is_file():
   if (p.parent/'status.json').is_file()and get(p.parent/'status.json')['state']=='failed':print('无文件',k,get(p.parent/'status.json')['provider']['failure'])
   continue
  item=retake(k);out.append(item)
  outp=Z/(k+'.json')
  if not outp.is_file()or get(outp)!=item:dump(outp,item)
  parts=[]
  for e in item['edits']:
   label=e['id'].split('_')[0]
   if e['diff']:label+='['+e['diff']+']'
   if not e['usable']:label+='?'
   else:label+=' %.2f'%e['ratio']+('-%.2fs'%e['pauses']if e['pauses']>.26 else '')
   parts.append(label)
  if show or any(c in ''.join(parts)for c in['[','?'])or any(e.get('ratio',0)>1.13 or e.get('ratio',.9)<.45 for e in item['edits']):print(k,item['speaker'],'  '.join(parts))
 print(len(out),'录音',sum(len(x['edits'])for x in out),'窗口')
if __name__=='__main__':scan([x for x in sys.argv[1:]if not x.startswith('--')], '--all'in sys.argv)
