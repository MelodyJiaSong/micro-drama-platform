from materials import *
import csv,math
h=load(rt/'materials.json');o=m/'takes'/'r02b_open7'; v7=load(m/'takes'/'v007'/'source.json')
q=Path(sys.argv[1]); logs=sorted(o.glob('verify-*.log'));assert len(logs)==1
proof={'log':sha(logs[0]),'editor':sha(o/'editor.txt'),'source':v7['sourceFingerprint'],'changes':[key for key,sign in v7['hashes'].items() if not (q/key).is_file() or sha(q/key)!=sign]}
print('Proof',proof,flush=True);print((o/'editor.txt').read_text())
for key in ['beg','canal','forest','hall','ask','gift','parting']:
 p=m/'replay'/'baseline'/key/'play.mp4'
 assert load(r/(key+'.played.json'))['sha256']==sha(p)
 proof[key]=sha(p)
for k in ['a611','a615','a616','a619','a621','a622','a624']:
 d=c/'actions'/k; md=(d/(k+'.md')).read_text(encoding='utf-8-sig')
 refs=sorted((d/'ref'/'observed'/'v02').glob('*.png'))
 assert all(z.relative_to(c).as_posix() in md for z in refs)
 save(k+'now',np.vstack([scale(read(p),1184) for p in refs]))
 proof[k+'refs']={z.relative_to(c).as_posix():sha(z) for z in refs}
 groups=re.split(r'^### ',md.split('## 原作证据')[1].split('## 复用')[0],flags=re.M)[1:]
 for z in refs:
  key=z.stem.split('_')[-1]
  scans=list(csv.DictReader((m/'replay'/'baseline'/key/'scan.csv').open(encoding='utf-8-sig')))
  seq=next(t for t in groups if z.name in t)
  snippets=re.findall(r'F([0-9]+) (\d+):(\d+)\.(\d+)',seq)
  errors=[(n,scans[int(n)]['ms']) for n,i,j,r0 in snippets if int(scans[int(n)]['ms'])!=int(i)*60000+int(j)*1000+int(r0)]
  print(k,key,len(snippets),'time mismatch',errors,flush=True)
 if k not in ['a622','a624']:continue
 t=m/'takes'/'v007'/k; u=d/'ref'/'unity'/'v007'; rep=o/k
 proof[k+'open']={p.name:sha(p) for p in rep.iterdir() if p.is_file()}
 print(k,'revived',sorted(proof[k+'open'].keys()))
 print(k,'diff in csv',[z for z in ['pose.csv','contact.csv','swords.csv','screen.csv','probe.txt'] if sha(rep/z)!=sha(t/z)])
 print(k,'probe',(rep/'probe.txt').read_text().splitlines()[0])
 print(k,'png mismatch',[(s.name,int(cv2.absdiff(read(s),read(u/s.name)).max())) for s in sorted(rep.glob('*.png')) if sha(s)!=sha(u/s.name)])
 assert len({sha(t/(z+'.csv')) for z in ['pose','color','white']}|{sha(rep/'pose.csv')})==1
 a=np.genfromtxt(rep/'pose.csv',delimiter=',',names=True,encoding='utf-8-sig')
 v=lambda p:np.column_stack([a[p+i] for i in 'XYZ'])
 dist=lambda p:np.linalg.norm(p,axis=1)
 def min_gap(a,b,c,d):
  frac=np.linspace(0.,1.,201)[None,:,None];p=a[:,None,:]+(b-a)[:,None,:]*frac
  v=d-c
  l=np.clip(np.sum((p-c[:,None,:])*v[:,None,:],axis=2)/np.sum(v*v,axis=1)[:,None],0,1)
  return np.linalg.norm(p-c[:,None,:]-l[:,:,None]*v[:,None,:],axis=2).min(axis=1)
 def minmax(x):return [float(x.min()),int(x.argmin()),float(x.max()),int(x.argmax())]
 def axes(p):return v('r'+p)-v('l'+p)
 hip=axes('Hip')
 gap={'knee':dist(axes('Knee')),'ankle':dist(axes('Foot')),'thigh':min_gap(v('rHip'),v('rKnee'),v('lHip'),v('lKnee')),'shin':min_gap(v('rKnee'),v('rFoot'),v('lKnee'),v('lFoot')),'side':np.sum(axes('Foot')*hip,axis=1)/dist(hip),'hand':dist(axes('Palm'))}
 for name,b in gap.items():print(name,minmax(b))
 print('knee overlaps',int((gap['knee']<.132).sum()),'steps',[(p,np.flatnonzero(np.diff((a[p+'FootY']>.0795).astype(int))).tolist()) for p in 'rl'])
 print('visible',float(a['visible'].min()),'fov',np.unique(a['fov']),'hip shift',list(map(float,v('hip')[-1]-v('hip')[0])),'camera swing',float(dist(np.diff(v('camera'),axis=0)).max()),'max movement',[(p,round(float(dist(np.diff(v(p),axis=0)).max()),4)) for p in ['hip','rFoot','lFoot','rPalm','lPalm']])
 for i in ([0,64,72,99,112,145,221] if k=='a622' else [0,65,73,98,164,165,190,205,219,251]):
  print('U',i,'hips',v('hip')[i].round(3),'ankle x',a['rFootX'][i],a['lFootX'][i],'knees',round(gap['knee'][i],4),'look',v('look')[i].round(3))
 np.savetxt(rt/(k+'_legs.csv'),np.column_stack([a['frame'],a['time'],*gap.values()]),header='frame,time,'+','.join(gap),delimiter=',',comments='',fmt='%.7f')
 def tile(x,name):
  s=np.zeros((196,320,3),dtype=np.uint8);s[:180]=scale(x,320);cv2.putText(s,name,(2,193),0,.45,(246,246,246),1,cv2.LINE_AA);return s
 def savegroup(n,tiles):save(n,np.vstack([np.hstack(tiles[i:i+4]) for i in range(0,len(tiles),4)]))
 names=['Front','Side','Back','ThreeQuarter','Top','Master','Detail','Contact','bare','core','white','Master']
 savegroup(k+'open',[tile(read(rep/(b+'.png')),k+' '+b) for b in names])
 save(k+'chart',scale(read(u/'analysis.png'),760))
 for mode in ['color','white']:
  p=u/(mode+'.mp4'); assert sha(p)==sha(t/p.name)
  indices=([0,12,25,39,56,62,65,72,78,90,99,112,127,144,159,174,188,205,214,221] if k=='a622' else [0,18,31,38,43,51,59,65,69,73,78,86,93,98,113,142,164,165,172,178,182,190,195,200,205,212,218,219,228,235,245,251])
  cap=cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);assert cap.isOpened() and cap.get(5)==30 and cap.get(7)==len(a)
  j=0;tiles=[]
  while True:
   ok,fr=cap.read()
   if not ok:break
   assert fr.shape[:2]==(720,1280) and np.max(fr[::8,::8])>20
   if j in indices:tiles.append(tile(fr,k+' '+mode+' U'+str(j)))
   j+=1
  cap.release();assert j==len(a)
  savegroup(k+mode,tiles)
  print('frames',mode,j,flush=True)
(rt/'proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False),encoding='utf-8')
