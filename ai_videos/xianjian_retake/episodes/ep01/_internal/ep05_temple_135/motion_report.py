"""Review all exposures and actual projected geometry, for both views of one take."""
from timeline import *
import csv,numpy as np,itertools,shutil,math
from stage import WORK,U
from survey_take import sheet
def read_csv(p):
 with p.open(encoding='utf-8-sig',newline='')as f:
  return [{k:float(v) if v else None for k,v in row.items()}for row in csv.DictReader(f)]
def inspect(take):
 rows=read_csv(take/'color.csv')
 whiteTake=WORK/'take2' if (WORK/'take2/white/0719.jpg').exists() else take
 white=read_csv(whiteTake/'white.csv')
 steel=read_csv(take/'color-steel.csv')
 assert steel==read_csv(whiteTake/'white-steel.csv')
 assert len(rows)==len(white)==720
 assert all(a[k]==b[k] for a,b in zip(rows,white)for k in a if not k.startswith('c6'))
 def array(keys):return np.array([[r[k]for k in keys.split()]for r in rows],dtype=float)
 cam=array('x y h');aim=array('tx ty th');axis=aim-cam
 axis/=np.linalg.norm(axis,axis=1)[:,None]
 def speed(v,order=1):return np.linalg.norm(np.diff(v,n=order,axis=0),axis=1)
 def peak(d):
  return [round(float(np.max(d)),6),int(np.argmax(d)+2)]
 by=collections.defaultdict(list)
 for s in steel:by[int(s['frame'])].append(s)
 assert all(1<=f<=720 for f in by)
 assert all(r['swords']==len(by[f])for f,r in enumerate(rows,1))
 spans=[]
 for ct,g in itertools.groupby(range(1,721),key=lambda f:len(by[f])):
  group=list(g)
  spans.append([group[0],group[-1],ct])
 # First contact of each sword from screen-right to screen-left. Measure at the local ground level.
 impacts=[]
 for slot in range(1,21):
  s=next(s for s in steel if 474<=s['frame']<=540 and s['slot']==slot and s['tipY']<.026)
  impacts.append([slot,int(s['frame']),round((s['frame']-1)/24,6),s['tipX'],s['tipZ'],s['screenX']])
 a=by[414];b=by[519]
 assert len(a)==16 and all(i['axisY']>.999 for i in a)
 assert len(b)==20 and all(i['axisY']<-.999 for i in b)
 assert len(set((i['tipX'],i['tipZ'])for i in b))==20
 assert not any(by[i] for i in [468,635,640,664,720])
 assert len(by[564])==1 and len(by[649])==1 and by[649][0]['axisY']<0
 assert np.all(np.diff(array('U')[:,0])>0)
 assert all(r['frame']==f and r['camera']==1 for f,r in enumerate(rows,1))
 assert len(set(r['FOV']for r in rows))==1
 for view in ['color','white']:
  files=sorted(((whiteTake if view=='white' else take)/view).glob('*.jpg'))
  assert len(files)==720 and all(int(p.stem)==i for i,p in enumerate(files))
  hashes=[sha(p) for p in files]
  assert len(set(hashes))==720
  put(A/f'{whiteTake.name if view=="white" else take.name}_{view}.json',hashes)
  if view=='white':
   times=[0,55,88,115,142,180,201,208,218,224,241,243,259,279,292,319,339,347,352,359,365,375,390,400,423,446,463,470,478,491,517,536,553,569,592,603,613,619,628,638,645,652,664,689,719]
   sheet([files[k]for k in times],A/f'{take.name}_review.jpg',268,5)
 boxes={k:[float(min(r[k] for r in rows if r[k]!=None)),float(max(r[k] for r in rows if r[k]!=None))]for k in ['bladeLeft','bladeBottom','bladeRight','bladeTop','c6left','c6right','c6top']}
 seen=next(i for i,r in enumerate(rows)if r['c1X']>0)
 assert all(.0<=s['screenX']<=1 and .0<=s['screenY']<=1 for s in steel)
 folder=PARTIAL/HERO
 folder.mkdir(exist_ok=True,parents=True)
 for src,dst in [('color.csv','camera.csv'),('color-steel.csv','steel.csv')]:shutil.copyfile(take/src,folder/dst)
 result={'take':take.name,'fps':24,'frames':720,'seconds':30,'cameraCount':1,'uniqueExposures':{'white':720,'color':720},'cameraSha':sha(folder/'camera.csv'),'steelSha':sha(folder/'steel.csv'),
 'movingCamera':{'maxStep':peak(speed(cam)),'accel':peak(speed(cam,2)),'maxDegrees':peak(np.degrees(np.arccos(np.clip((axis[:-1]*axis[1:]).sum(1),-1,1))))},
 'rigTimeIncreasing':True,'C6hipsStep':peak(speed(array('c6hipsX c6hipsY c6hipsH'))),'C1visible':seen+1,'minC1AfterEntry':min(x['c1X']for x in rows[seen+12:]),
 'screenBounds':boxes,'swordCounts':spans,'impacts':impacts,'distToXiao':min(math.hypot(i['tipX']+3.424,i['tipZ']-.281) for i in b),
 'keyFrames':[{**m,'n':len(by[m['frame']]),'actualU':rows[m['frame']-1]['U'],'errorMs':round((m['frame']-1)*1000/24-m['localMs'],3)}for m in get(Z/'timing.json')['matches']]}
 put(folder/'keyframes.json',result)
 for k,v in result.items():
  if k=='impacts':print(k,[x[1] for x in v])
  elif k=='keyFrames':print('max ms delta',max(abs(e['errorMs'])for e in v))
  else:print(k,v)
def support(take):
 files=[]
 for idx in [3,4,12,17]:
  frame=sorted((take/KEYS[idx]).glob('*.jpg'));assert len(frame)==24*MOVES[idx]
  files.extend([frame[int((len(frame)-1)*i/5)]for i in range(6)])
 sheet(files,A/f'{take.name}.jpg',258,4)
if __name__=='__main__':support(WORK/'r9');inspect(WORK/(sys.argv[1] if len(sys.argv)>1 else 'take1'))
