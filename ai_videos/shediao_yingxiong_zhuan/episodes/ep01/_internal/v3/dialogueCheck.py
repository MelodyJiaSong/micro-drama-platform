"""把已合成整集的远程转写和每个原始口条逐字对照，保存听审定位。"""
from edition import *
from difflib import SequenceMatcher
import re
def compare(studio,version):
 c=E/'cue/_internal/v3'
 p=c/'qc'/('dub_'+version)/'scribe.json'
 doc=get(p);master=V/('soundtrack_'+version+'.m4a')
 assert sha(master)==doc['source_sha256'] and doc['http_status']==200
 rows=get(c/studio/'stamps.json');voice=get(c/studio/'review.json')
 data=doc['actual_transcription']
 def text0(s):return ''.join(re.findall('[一-龥A-Za-z0-9]',s))
 ref='';index=[]
 for row in rows:
  ref+=text0(row['text']);index+=[row['id']]*len(text0(row['text']))
 hyp='';stamps=[]
 for item in data['words']:
  if item.get('type')=='audio_event':continue
  s=text0(item['text']);hyp+=s
  for i in range(len(s)):
   stamps.append(round(item['start']+(item['end']-item['start'])*i/len(s),4))
 aset={a['id']:a for a in rows};w=SequenceMatcher(a=ref,b=hyp,autojunk=False)
 issues={};equal=0;err=[]
 for tag,a,b,c0,d in w.get_opcodes():
  if tag=='equal':
   equal+=b-a
   continue
  t=index[min(len(index)-1,a)];u=index[max(a,b-1)]if a<len(index)else t
  r=dict(tags=tag,expected=ref[a:b],heard=hyp[c0:d],key=t,last=u,around=round(aset[t]['inF']/24,2),time=stamps[min(c0,len(stamps)-1)])
  issues.setdefault(t,[]).append([ref[a:b],hyp[c0:d]])
  err.append(r)
 note=dict(media=sha(master),transcript=sha(p),studio=sha(c/studio/'review.json'),cues=207,changes=err,reference=len(ref),recognized=len(hyp),exact=equal,issues=issues)
 dump(c/studio/('compare_'+version+'.json'),note)
 print('相同汉字',equal,'文本',len(ref),'转写',len(hyp),'复听窗口',len(issues),'首尾',stamps[0],stamps[-1])
 print(' '.join(k+' '+','.join('/'.join(v)for v in z)for k,z in issues.items()))
 print('未整字命中',[(r['key'],r['expected'],r['heard'])for r in err if len(r['expected'])>=4])
if __name__=='__main__':compare(*sys.argv[1:])
