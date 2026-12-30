from doorjoin import *
import cv2
p=rd(one/'preview.json'); src=R/p['video']
assert sha(src)==sha(movie)==rd(Z/'release.json')['sha']
def frames(f):
 # Match the concat encoder's BT.709 output matrix for the untagged inputs.
 cm=('scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,' if f.suffix=='.mkv' and f.stem!='6950' else '')
 return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','5','-i',str(f),'-map','0:v:0','-an','-filter_threads','2','-vf',cm+'extractplanes=y,scale=144:80:flags=area','-fps_mode','passthrough','-f','rawvideo','pipe:1']),np.uint8).reshape(-1,80,144)
with ThreadPoolExecutor(2)as ex:x,w=list(ex.map(frames,[prior,src]))
assert len(x)==len(w)==N; x=x.copy()
unchanged=np.ones(N,bool);cuts=rd(Z/'patch.json')
for a in cuts:
 l,r=a['start'],a['end'];v=frames(Z/f'{l}.mkv');assert len(v)==r-l
 unchanged[l:r]=False
 x[l:r]=v
diff=np.mean(abs(w.astype('i2')-x.astype('i2')),axis=(1,2))
print('Unchanged frames',sum(unchanged),'patched',sum(~unchanged),'max diff',diff.max(),diff.argmax(),flush=True)
print([(z['start'],round(diff[z['start']:z['end']].mean(),3), round(diff[z['start']:z['end']].max(),3)) for z in cuts],flush=True);np.save(Z/'lumadiff.npy',diff);assert diff.max()<2
before=wav(str(prior));after=wav(str(src))
checks=[]
for a,b in [(37.5,70.5),(135,145),(196,219),(282,299)]:
 x=portion(before,a,b).ravel().astype('d'); y=portion(after,a,b).ravel().astype('d')
 c=float(x@y/np.linalg.norm(x)/np.linalg.norm(y));assert c>.996
 checks.append([a,b,c])
save(Z/'proof.json',dict(sha=sha(src),total=len(w),preserved=int(sum(unchanged)),changed=int(sum(~unchanged)),maximumDeviation=round(float(diff.max()),4),audio=checks))
print(checks)
sample([('review',src,[3291,3410,3441,3452,4580,4880,5069,5116,5161,5180,6828,6861,6879,6896,6910,6916,6948,6968,7000,7049])],'doorset',245,cols=5)
