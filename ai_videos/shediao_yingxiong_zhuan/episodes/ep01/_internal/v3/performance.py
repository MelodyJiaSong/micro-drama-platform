"""剪后声画共用的时间映射。单位是原片的帧，可含小数。记录词级时码、分字估算及人工干预。"""
from sessionH import *
from articulate import visemes
from conform import split_text,tt
import math,re
def mapping(studio):
 path=C/studio;meta=get(path/'projection.json')
 assert meta['changes']==editorial() and meta['notes']==sha(V/'supervision.json')
 assert pl==meta['lines']
 rec=get(path/'review.json')
 assert rec['available']==len(rec['takes'])==207 and not rec['missing'] and not rec['exceptions']
 plan=ordering(selections());result=[]
 for m in rec['takes']:
  id=m['id'];name=m['take'];p=plan[id];c=lines[id]
  log=get(Z/(name+'.json'));assert m['words']==log['transcript'] and m['input']==log['source']['sha256'] and name==p['take']
  e=next(g for g in log['edits'] if g['id']==id)
  times=p.get('manual',e.get('chars',[]))
  marker='人工' if p.get('manual')else '词内均分'
  if id=='a06_2' and name=='d004':assert times[0][0]=='啊';times=times[1:];marker+='，移出前句句尾'
  if p.get('cut'):
   start,end,_,_=p['cut']
   times=[q for q in times if q[1]>=start-.04 and q[2]<=end+.05]
   marker+='，实听拆句'
  if id in ('a23_1','b05_2'):
   i=next(j for j,b in enumerate(times)if b[0]=='儿')
   a0,b0,c0=times[i-1];times[i-1:i+1]=[[a0+'儿',b0,times[i][2]]];marker+='，合并儿化'
  if id in ('a05_1','c14_2','c15_1'):
   suffix,right={'a05_1':('啊',2.64),'c14_2':('啊',3.41),'c15_1':('儿',2.079)}[id]
   times[-1]=[times[-1][0]+suffix,times[-1][1],right];marker+='，合入尾音'+suffix
  if id=='e14_1'and name=='j039':
   times[0][1]=start;times[-1][2]=end;marker+='，提取中句'
  # Apply the same removed lengths as the actual 48 kHz dialogue edit.
  def warp(t):
   u=t-times[0][1]
   for _,a,b,d in m['edl']:u-=d*np.clip((t-a)/(b-a),0.,1.)
   return float(round((m['first_word']+u/m['tempo'])*24,4))
  def char(ix,r,letter):
   glyph,start,end=r
   return [letter,glyph,warp(start),warp(end)]
  text=unpunct(c['words'])
  assert len(text)==len(times),(id,text,times)
  chars=[char(i,r,lit)for i,(lit,r)in enumerate(zip(text,times))]
  assert abs(chars[0][2]-m['first_word']*24)<.2 and abs(chars[-1][3]-m['last_word']*24)<.52,(id,chars[-1],m['last_word'])
  # A few ASR words have coincident edges. Redistribute across their nearest voiced neighbours,
  # preserving phrase duration and recording the resulting estimates, without changing the ASR file.
  short=[j for j,g in enumerate(chars) if g[3]-g[2]<.82]
  if short:
   marker+='，邻音分摊'+','.join(str(j+1)for j in short)
   for j in short:
    if chars[j][3]-chars[j][2]>=.82:continue
    lo=hi=j
    while (chars[hi][3]-chars[lo][2])/(hi-lo+1)<1.35:
     if lo==0 and hi==len(chars)-1:break
     left=999 if lo==0 else (chars[lo][2]-chars[lo-1][3])-.6*(chars[lo-1][3]-chars[lo-1][2])
     right=999 if hi==len(chars)-1 else (chars[hi+1][2]-chars[hi][3])-.6*(chars[hi+1][3]-chars[hi+1][2])
     if left<=right:lo-=1
     else:hi+=1
    s0=chars[lo][2];s1=chars[hi][3];step=(s1-s0)/(hi-lo+1)
    for ix in range(lo,hi+1):chars[ix][2:]=[round(s0+(ix-lo)*step,4),round(s0+(ix-lo+1)*step,4)]
  assert min(e[3]-e[2]for e in chars)>0,(id,chars)
  result.append(dict(id=id,sid=c['sid'],who=c['who'],name=c['speaker'],text=c['words'],inF=chars[0][2],outF=chars[-1][3],span=chars,source=m['input'],record=name,method=marker))
 result.sort(key=lambda x:x['inF'])
 assert min(q['inF']-p['outF']for p,q in zip(result,result[1:]))>1.52
 return path,meta,result
def speech(path,d):
 # Interpolate the consonant attack, peak vowel and release from the actor timing. Do not mouth a silent pause.
 a=lines[d['id']]
 q=visemes(a);chars=[cc for cc in q['ch']if cc[1]]
 assert int(a['who'])==q['key']
 t=sids[a['sid']];s=t['frame'];end=s+t['frames']
 u=math.floor(max(s,d['inF']-1.52));v=math.ceil(min(end,d['outF']+1.17))
 assert u<v and len(chars)==len(d['span'])
 ref=np.array(q['shape']);raw=np.arange(len(ref))+.415
 pts=[u-.59];keys=[[0.,0.,0.]];spoken=[]
 for (letter,syl,i,j),(c,heard,b,e)in zip(chars,d['span']):
  assert letter==c
  if letter=='桧'and '秦桧'in a['words']:syl='hui'
  gap=b-pts[-1]
  if gap>2.64:
   pts.extend([pts[-1]+1.205,b-.705]);keys.extend([[.023,.028,.015],[.04,.03,.021]])
  for step in (.062,.435,.849):
   offset=i+step*(j-i);pos=b+step*(e-b)
   shape=[float(np.interp(offset,raw,ref[:,r]))for r in range(3)]
   if letter=='桧'and syl=='hui':
    shape=[[.157,.48,.14],[.45,.677,.47],[.22,.23,.87]][[.062,.435,.849].index(step)]
   pts.append(max(pts[-1]+.013,pos));keys.append(shape)
  spoken.append([letter,syl,heard,round(b-u,4),round(e-u,4)])
 pts.append(pts[-1]+1.12);keys.append([0.,0.,0.])
 y=u+np.arange(v-u)+.415
 shape=np.array([np.interp(y,pts,np.array(keys)[:,axis]) for axis in range(3)]).T
 assert np.max(shape[:,0])>.04 and np.min(shape)>-.01,d['id']
 return dict(cue=d['id'],sid=a['sid'],key=q['key'],enter=u,exit=v,spoken=spoken,shape=shape.round(5).tolist(),take=d['record'],recording=d['source'])
def build(studio,tag):
 path,meta,result=mapping(studio)
 items=[speech(path,d)for d in result]
 tagdata=dict(hz=24,mode='剪后音频实长。服务转写的词时码内分字，分口型。两处短呼与连读由回听定位。非动捕。',items=items,
 source=sha(V/'voices.json'),script=sha(V/'articulate.py'),conform=sha(Path(__file__)),review=sha(path/'review.json'),version=sha(path/'projection.json'))
 def file(f,a):
  if f.exists():assert get(f)==json.loads(json.dumps(a)),f
  else:dump(f,a)
 file(V/'retake'/('spoken_'+tag+'.json'),tagdata)
 file(path/'stamps.json',result)
 print('实际记录',len(items),'分字时码',sum(len(r['spoken'])for r in items),'帧',sum(len(r['shape'])for r in items))
 print('摘要',sha(V/'retake'/('spoken_'+tag+'.json')),sha(path/'stamps.json'))
if __name__=='__main__':build(*sys.argv[1:])
