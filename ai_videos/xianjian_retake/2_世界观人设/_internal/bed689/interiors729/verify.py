from pathlib import Path
import json,re,collections,hashlib,math
o=Path(__file__).resolve().parent;b=o.parent;m=b/'m42'
def read(path):return json.loads(path.read_bytes())
def obj(v):return read(o/(v+'_observed.json'))
p=obj('m38_yuhang'); d=obj('m42_yuhang'); z=obj('m42_yuhang_after')
def center(r):return tuple(round((a+b)/2,3) for a,b in zip(*r[:2]))
def nm(k):return re.sub(r'\.\d+$','',k)
def size(r):return tuple(round(b-a,3)for a,b in zip(*r[:2]))
def group(obs=d,match='.',box=(-15,15,-14,7,-.3,7.5)):
 for n,r in obs.items():
  x,y,h=center(r);lo,hi,bot,top,fl,roof=box
  if lo<=x<=hi and bot<=y<=top and fl<=h<=roof and re.search(match,n):yield n,r
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
src=read(b/'m38/v2/acceptance.json'); q0=read(o/'m38_yuhang_source.json');q1=read(o/'m42_yuhang_source.json');q2=read(o/'m42_yuhang_after_source.json')
result={}
for k,t in src['tables'].items():
 if t['card']=='inn' or k.startswith('yuhang_after'):continue
 prev=q0['anchors'][t['card']];now=q1['anchors'][t['card']]
 align=[x for x,v in now.items()if v==prev.get(x) and v['aligned']]
 result[k]=dict(locked=[v['id']for v in t['dimensions']if v['locked'] and v['id']in (1,3)],compared=len(now),same=len(align),changed=[x for x in now if x not in align],review=t['reviews'])
 print(k,result[k])
assert src['projects']['yuhang']['project']['sha256']==q0['project_sha']
assert src['projects']['yuhang']['layout']['sha256']==q0['layout_sha']
out={'inherit':result,'actor':{},'current':{}}
for k,j in [('yuhang',q1),('yuhang_after',q2)]:
 assert j['project_sha']==sha(m/(k+'_689.blend')) and j['layout_sha']==sha(m/(k+'_layout.json'))
 actual=out['current'][k]=dict(project=j['project_sha'],layout=j['layout_sha'],portals=[])
 for suffix in ('through','sweep729'):
  f=m/(k+'_'+suffix+'.json');e=read(f);assert e['project']==j['project_sha']
  if suffix=='through':
   assert e['layout']==j['layout_sha'] and not e['incomplete']and not e['contacts'];actual['portals']=[v for v in e['portals']if v['start']in ('west','middle','bed','kitchen','lower','annex','sickbed','store')]
  else:actual['motion']={key:[val['samples'],val['start'],val['end'],val['hits']] for key,val in e['components'].items()if '西舍'not in key}
  actual[suffix]=sha(f)
 for room in ('hall','loft','bed','kitchen','lower','annex','middle','west','store','linklower','linkannex'):
  f=m/(k+'_actor_'+room+'.json');t=read(f);assert t['project']==j['project_sha'] and t['layout']==j['layout_sha']
  lines=t['trace']; assert len(lines)==t['poses'] and not t['ground'] and not t['intersections']
  data=out['actor'][k+'/'+room]=dict(hash=sha(f),poses=t['poses'],standing=t['standing'],shoulder=t['shoulder'],ground=t['ground'],intersections=t['intersections'],segments={})
  for i,v in enumerate(lines):
   tag=v[0];seg=data['segments'].setdefault(tag,[i,i,v[2:5],v[2:5]]);seg[1]=i;seg[3]=v[2:5]
  if k=='yuhang':print(room,[(tag,*v[:2])for tag,v in data['segments'].items()][:9])
  if room=='hall' and k=='yuhang_after':
   fallen=[(n,r)for n,r in z.items()if d.get(n)!=r and r[1][2]<.75 and r[0][2]>-.02]
   def delta(pt,box):
    x,y=pt;return math.hypot(max(box[0][0]-x,x-box[1][0],0),max(box[0][1]-y,y-box[1][1],0))
   dist,i,n=min((round(delta(v[2:4],r),4),i,n)for i,v in enumerate(lines)for n,r in fallen)
   print('fallen nearest',dist,i,n,lines[i]); print('state',[n for n,r in fallen])
   data['nearestFallen']=[dist,i,n,lines[i]]
   print('cup',z['翻茶杯'])
   probes=[]
   for A,B in [((3.4,-10.2),(3.4,-6.52)),((3.4,-8.44),(.5,-8.44)),((.13,-8.44),(.13,-6.33))]:
    nearby=[(n,r) for n,r in z.items() if r[4] is False and r[5]>0 and r[1][2]>.04 and r[0][2]<1.77 and r[1][0]>-1 and r[0][0]<4.5 and r[1][1]>-11 and r[0][1]<-5]
    probe=[tuple(a+(b-a)*t/200 for a,b in zip(A,B))for t in range(201)]
    margin=min((round(delta(pt,r),5),n,pt)for pt in probe for n,r in nearby)
    nf=min((round(delta(pt,r),5),n,pt)for pt in probe for n,r in fallen)
    print('new',A,B,'world',margin,'fallen',nf)
    probes.append(dict(A=A,B=B,steps=200,world=margin,fallen=nf))
   data['probe']=probes
(o/'verified.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
