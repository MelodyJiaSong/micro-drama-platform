from detail import *
ed=json.loads((Z.parent/'angles/native/edit.json').read_text('utf-8-sig'))['sources']
pairs=[]
for i,k in [(5,5120),(6,5294),(8,7048)]:
 p,first,dur,grade,sha=ed[i]
 assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha
 t=k-sum(x[2]for x in ed[:i])+first
 print(i,p,t)
 im=grab(p,[t])[t]
 pairs.append((k,im));pairs.append((k,grab(P,[k])[k]))
pairs.append((4696,grab(E/'previews/ep01_threshold_cut/screen_41ccbea8a54c.mp4',[4696])[4696]));pairs.append((4696,grab(P,[4696])[4696]))
sheet('before_after',pairs,2,480)
