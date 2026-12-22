from inspect15 import *
from deliver14 import test as prior_tests
from join9 import tc
import copy
def base():
 o=copy.deepcopy(original)
 for name in ['clips','audio']:o[name]=[u for u in o[name]if u['ix']>=0]
 o['items']=[x for x in o['items']if x['t']<start/24]
 o['cues']=[x for x in o['cues']if x['a']<start/24]
 o['chapters']=o['chapters'][:7];o['frames']=start
 assert len(o['items'])==40 and len(o['clips'])==52
 return o
def draw(o,i,elements,lines,details=None):
 # elements (first frame, exclusive last frame, optional video correction)
 # lines (shot number, start of action, speech in, speech out, optional revised wording)
 chapter=keys[i].split('_')[1];st=script[keys[i]];m=read(raw/f'{i}.json');u=o['frames']
 assert m['source_sha']==sha(m['source'])==ledger(i)['sha']
 if i in (0,3):
  ch=next(x for x in original['chapters']if x['id']==chapter);o['chapters'].append(dict(ch,t=u/24))
 for l,h,*fx in elements:
  if h is None:h=m['frames']
  assert 0<=l<h<=m['frames']
  o['clips'].append(dict(ix=i+18,at=u,count=h-l,path=m['source'],sha=m['source_sha'],frames=[l,h],fx=fx[0] if fx else '',key=keys[i]))
  if o['audio'][-1]['ix']==i+18 and o['audio'][-1]['b']==l:o['audio'][-1]['b']=h
  else:o['audio'].append(dict(ix=i+18,at=u,a=l,b=h,key=keys[i]))
  u+=h-l
 def timecode(f):
  for z in o['audio']:
   if z['ix']==18+i and z['a']<=f<=z['b']:return (z['at']+f-z['a'])/24
  raise ValueError((i,f))
 for j,(no,mark,a,h,*alt)in enumerate(lines):
  key=chapter+'_st'+str(no);it=next(x for x in original['items']if x['shot']==key)
  t=timecode(mark);text=''
  if a is not None:
   speaker,text=st['lines'][j]
   if alt:text=alt[0]
   o['cues'].append(dict(id=501+len(o['cues']),key=keys[i],shot='st'+str(no),speaker=speaker,text=text,a=timecode(a),b=timecode(h)))
  detail=(details or {}).get(no, (speaker+'：'+text if text else '逍遥跑回客栈。'))
  o['items'].append(dict(it,detail=detail,note=detail,subtitle=text,t=t))
 o['frames']=u
def finalize(o,thumbs={}):
 for j,x in enumerate(o['items'][40:],40):
  h=o['items'][j+1]['t']if j+1<len(o['items'])else o['frames']/24
  x.update(end=h,photoAt=x['t']+thumbs.get(x['shot'],.48*(h-x['t'])),badge='%.2f 秒'%(h-x['t']))
 check(o);save(out/'edit.json',o);print('frames',o['frames'],o['frames']/24,flush=True)
def check(o):
 prior_tests(o)
 assert all(z['ix']>=0 and 'renders/' in z['path'] and sha(z['path'])==z['sha']and z['count']==z['frames'][1]-z['frames'][0]for z in o['clips'])
 assert len(o['items'])==57 and all(u['shot']==v['shot']for u,v in zip(o['items'],original['items']))
 assert all(q['a']<q['b'] for q in o['cues']) and all(o['chapters'][j]['t']==next(z['t']for z in o['items']if z['chapter']==k['id']) for j,k in enumerate(o['chapters']))
 assert {z['ix'] for z in o['clips']if z['at']>=start}==set(range(18,23))
 assert len([z for z in o['cues']if z['a']>=start/24])==16
def render(o):
 first=prior/'town_raw.mp4'
 assert int(probe(first)[0]['nb_frames'])==start
 sub=[z for z in o['clips']if z['at']>=start]
 with ThreadPoolExecutor(4)as pool:parts=list(pool.map(part,sub))
 paths=[(first,start)]+[(p,z['count'])for p,z in zip(parts,sub)]
 txt=out/'all.txt';txt.write_text(''.join("file '%s'\nduration %.9f\n"%(p.as_posix(),n/24)for p,n in paths),'utf8')
 ff('-f','concat','-safe','0','-i',txt,'-map','0:v','-c','copy','-an','-video_track_timescale',24000,out/'all_raw.mp4')
 assert int(probe(out/'all_raw.mp4')[0]['nb_frames'])==o['frames']
 save(out/'picture.json',dict(edl=sha(out/'edit.json'),all=sha(out/'all_raw.mp4'),cuts=[dict(src=rel(p),frames=n,sha=sha(p))for p,n in paths]))
