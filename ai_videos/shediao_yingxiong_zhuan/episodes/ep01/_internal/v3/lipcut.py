"""只用已听录音的远程词时码校正现有口形。对未取得选段的镜头保留原试排，无声戏也不凭空增字。"""
from placeVoice import *
def match(src,tag,parts=None):
 original=get(V/'retake/diction.json')
 where=V/'retake'/('spoken_'+tag+'.json')
 found={}
 for f in src:
  for y in get(f)['lines']:
   if parts is not None and lines[y['id']]['sid']not in parts:continue
   found[y['id']]=y
 out=original.copy();arr=[];used=[]
 for q in original['items']:
  if q['cue']not in found:arr.append(q);continue
  m=found[q['cue']];x=get(Z/(m['take']+'.json'))
  assert x['source']['sha256']==m['input']
  ed=next(e for e in x['edits']if e['id']==q['cue'])
  chars=[(a,b,c,d)for a,b,c,d in q['ch']if b];spans=ed['chars']
  if q['cue']=='a06_2'and m['take']=='d004':spans=spans[1:]
  if len(chars)!=len(spans):print('口形保留',q['cue']);arr.append(q);continue
  dur=q['exit']-q['enter'];base=m['first_word'];ws=np.array(q['shape']);raw=np.arange(dur)+.415
  p=[-.5];v=[[0.,0.,0.]]
  report=[]
  def timewarp(t):
   stamp=t-spans[0][1]
   for _,a,b,amount in m['edl']:
    if t>a:stamp-=amount*min(1.,(t-a)/max(.001,b-a))
   return (base+stamp/m['tempo'])*24-q['enter']
  yy=np.array([[max(0.,j)for j in a] for a in ws])
  for (a,b,c,d),(ch,i,j)in zip(chars,spans):
   low=timewarp(i);high=max(low+.21,timewarp(j));gap=low-p[-1]
   if gap>2.87:
    p.extend([p[-1]+1.5,low-.47]);v.extend([[.026,.031,.019],[.04,.025,.023]])
   for step in (.095,.445,.834):
    xx=c+(d-c)*step
    p.append(max(p[-1]+.014,low+(high-low)*step))
    v.append([np.interp(xx,raw,yy[:,idx])for idx in range(3)])
   report.append([a,b,ch,round(low,4),round(high,4)])
  p.append(p[-1]+1.53);v.append([0.,0.,0.])
  shape=np.array([np.interp(raw,p,np.array(v)[:,j])for j in range(3)]).T.round(5).tolist()
  arr.append(dict(q,shape=shape,spoken=report,take=m['take'],recording=m['input']))
  used.append([q['cue'],m['take'],m['input'],len(spans)])
 out.update(items=arr,mode='按剪后远程词时码校正的段落见 used。保留演员呼吸，不等同音素级动捕。',used=used,conform=sha(Path(__file__)),edits={rel(f):sha(f)for f in src})
 if where.exists():assert get(where)==out
 else:dump(where,out)
 print(len(used),'台词',sum(i[-1]for i in used),'音节')
if __name__=='__main__':match([C/'studio1/s31/alignment.json'],'last')
