from evidence import *
import numpy as np
def C(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def process():
 data=js(x/'inputs.json');changes=js(x/'changes.json')
 evidence={}
 for s,peak in zip(S,[520,250,288]):
  key=s.name[:5];p=m/'takes/r04_open8'/key;t=m/'takes/v008'/key;u=s/'ref/unity/v008';records=list(p.glob('*.png'))
  table={}
  for f in ('pose.csv','screen.csv','swords.csv','contact.csv'):
   table[f]=sha(p/f)==sha(t/f)
  for f in ('color.csv','white.csv'):table[f]=sha(p/'pose.csv')==sha(t/f)
  print(key,'tables',table,'pictures',len(records))
  camdiff={}
  for a in records:
   if sha(a)!=sha(u/a.name):
    v=np.abs(np.array(Image.open(a)).astype('int16')-np.array(Image.open(u/a.name)).astype('int16'))
    camdiff[a.name]=[int(v.max()),int(np.count_nonzero(v))]
  print('cams delta',camdiff)
  pose=C(p/'pose.csv');sw=C(p/'swords.csv');scr=C(p/'screen.csv')
  oldart={a.split('/')[-1]:h for a,h in orig.items() if 'skills/'+key in a and ('film/' in a or 'peak_v' in a)}
  print('new art',[f for f in changes[key]['active'] if sha(s/f)!=oldart.get(f.split('/')[-1])])
  print('movies same as v7',[sha(u/f)==orig[(u/f).relative_to(c).as_posix().replace('/v008/','/v007/')] for f in ['color.mp4','white.mp4']])
  if key=='k6002':
   tips={int(z['frame']):z for z in sw}
   for n in (61,82,214,275,520,625,669,824,870,946,962,1061):
    y=pose[n];z=tips.get(n)
    print(n,'hipY,RfootY,LfootY,RpalmY,LpalmY',*(y[w+'Y'] for w in ('hip','rFoot','lFoot','rPalm','lPalm')), 'tipY', z['tipY'] if z else 'none')
  if key=='k6003':
   srows=[float(q['bottom']) for q in scr[215:243]]
   print('screen',all(a>b for a,b in zip(srows,srows[1:])), 'maxChange',max(a-b for a,b in zip(srows,srows[1:])))
   print('firstFull',min(i for i,q in enumerate(scr) if q['top'] and float(q['top'])<=1))
   print('pause',len(set(tuple([q[n] for n in ('gripX','gripY','gripZ','tipX','tipY','tipZ')]) for q in sw if 177<=int(q['frame'])<=214)))
   for n in (215,221,227,228,235,239,240,241,242,243,244,249,250,255,260,266):
    print(n,'rFootY/left/palm',pose[n]['rFootY'],pose[n]['lFootY'],pose[n]['rPalmY'])
  evidence[key]={'same':table,'cameras':camdiff,'frames':len(pose),'raw_pose_sha':sha(p/'pose.csv')}
  for q in ['color','white']:
   receipt=js(x/(key+'_'+q+'_play.json'))
   assert receipt['rate']==1 and receipt['played']==[0,receipt['duration']] and receipt['sha256']==sha(u/(q+'.mp4'))
  if (p/'edit-trace').exists():
   a=C(p/'edit-trace'/'pose.csv')
   diffs=[n for n in range(len(pose)) if pose[n]!=a[n]]
   print('author probe measured changed frames',len(diffs),min(diffs),max(diffs))
 put(x/'reopen.json',evidence)
if __name__=='__main__':process()
