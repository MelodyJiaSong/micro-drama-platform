from pathlib import Path
import numpy as np, cv2, hashlib, json,sys
cv2.setNumThreads(1)
r=Path(__file__).resolve().parent;m=r.parents[1];c=m.parents[1]; o=m/'takes'/'r02b_open'; t=m/'takes'/'v006'; q=Path(sys.argv[1]); keys='a611 a615 a616 a619 a621 a622 a624'.split()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return cv2.imdecode(np.frombuffer(p.read_bytes(),dtype='uint8'),1)
def small(p,name):
 img=cv2.resize(read(p),(320,180),interpolation=cv2.INTER_AREA)
 z=np.zeros((198,320,3),dtype=np.uint8); z[:180]=img
 cv2.putText(z,name,(2,193),0,.45,(255,255,255),1,cv2.LINE_AA)
 return z
def save(n,img):(r/(n+'.jpg')).write_bytes(cv2.imencode('.jpg',img,[1,96])[1])
source=json.loads((t/'source.json').read_text(encoding='utf-8')); proof={'package':sha(c/source['artifact']),'source':source['sourceFingerprint'],'log':sha(next(o.glob('*.log'))),'editor':sha(o/'editor.txt'),'versioned_changes':[s for s,h in source['hashes'].items() if not (q/s).exists() or sha(q/s)!=h]}
print(proof,flush=True)
print((o/'editor.txt').read_text(encoding='utf-8'),flush=True)
print((o/'a611'/'probe.txt').read_text(encoding='utf-8').splitlines()[0],flush=True)
arr=[]; rows=[]; printed=[]
for a in keys:
 d=o/a; f=c/'actions'/a/'ref'/'unity'/'v006'; pre=json.loads((r/(a+'.json')).read_text(encoding='utf-8'))
 proof[a]={p.name:sha(p) for p in d.iterdir() if p.is_file()}
 files=sorted(d.glob('*.png'))
 mismatch=[]
 for file in files:
  orig=f/file.name
  if sha(file)!=sha(orig):mismatch.append([file.name, int(np.count_nonzero(cv2.absdiff(read(file),read(orig)))), int(cv2.absdiff(read(file),read(orig)).max())])
 dif=[i for i in ['pose.csv','contact.csv','screen.csv','swords.csv','probe.txt'] if sha(d/i)!=sha(t/a/i)]
 arr.append(np.hstack([small(d/(b+'.png'),a+' '+b) for b in ['Master','Side','bare','white']]))
 rows.append(np.hstack([small(d/(b+'.png'),a+' '+b) for b in ['Front','Back','ThreeQuarter','Top','Detail','Contact','core']]))
 z=np.genfromtxt(d/'pose.csv',delimiter=',',names=True)
 print(a,'files',len(files),'mismatch',mismatch,'diff',dif,'probe', (d/'probe.txt').read_text(encoding='utf-8').splitlines()[0],flush=True)
 if a=='a624':
  v=lambda p:np.column_stack([z[p+i] for i in 'XYZ'])
  ks=np.linalg.norm(v('rKnee')-v('lKnee'),axis=1);bad=np.flatnonzero(ks<.132)
  intervals=[(int(b[0]),int(b[-1])) for b in np.split(bad,np.flatnonzero(np.diff(bad)>1)+1)]
  print('knee',float(ks.min()),int(ks.argmin()),'violations',len(bad),intervals,'U65 U73 U98 U164',ks[[65,73,98,164]],flush=True)
  np.savetxt(r/'a624_knee.csv',np.column_stack([np.arange(len(z)),z['time'],ks,ks-.132]),fmt=['%d','%.4f','%.6f','%.6f'],delimiter=',',header='frame,time,knee_centres_m,surface_gap_m',comments='')
 if a=='a622':
  print('axis U64,72,99,112',[(i,z['rPalmX'][i],z['lPalmX'][i]) for i in [64,72,99,112]],flush=True)
 chart=read(f/'analysis.png'); printed.append(cv2.resize(chart,(470,round(chart.shape[0]*470/chart.shape[1])),interpolation=cv2.INTER_AREA))
 matches=[s for s,h in pre['hashes'].items() if sha(c/s)!=h]
 print('revised files',matches,flush=True)
save('reopen',np.vstack(arr)); save('reopen_detail',np.vstack(rows))
if len(set(x.shape for x in printed))==1:save('charts',np.vstack([np.hstack([*printed,np.zeros_like(printed[0])][j:j+2]) for j in range(0,8,2)]))
(r/'open_proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False),encoding='utf-8')

