from encode import *
import cv2,numpy as np,os,hashlib
os.chdir(w)
keys=json.loads(Path('keys.json').read_text());m=np.load('mats.npy',mmap_mode='r')
cam=np.load('geometry.npz')['cam']
def obj(k):return m[:,keys.index(k)]
def loc(k):return obj(k)[:,:,3]
blade=obj('01_Jian/BLADE');pt=blade[:,:,3]
sl=slice(60,721)
checks={}
for s in ['1','-1']:
 pos=loc('02_Xiao/boot'+s)
 local=np.einsum('fij,fi->fj',blade[:,:,:3],pos-pt)
 assert np.max(np.ptp(local[sl],axis=0))<.0002
 checks['boot'+s]=local[sl].mean(axis=0).tolist()
witch=loc('03_Matron/mantle')
on=np.where(witch[:,0]!=0)[0]
checks['chaseGap']=float(np.min(pt[on,0]-witch[on,0]))
assert checks['chaseGap']>7
assert not [k for k in keys if k.startswith('03_Matron') and any(s in k.lower() for s in ('sword','blade','jian'))]
checks['afterImpact']=float(np.ptp(pt[721:],axis=0).max())
checks['aboveWater']=float((pt[468:684,2]-loc('11_Grotto/floor')[468:684,2]-.5).min())
checks['cameraSpeeds_m_per_sec']=(np.linalg.norm(np.diff(cam[465:471,:3],axis=0),axis=1)*24).tolist()
checks['cameraFov_mm']=[float(cam[:,6].min()),float(cam[:,6].max())]
checks['sha']={}
print(checks,flush=True)
def checkclip(k,frames):
 f=dest/(k+'.mp4')
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames,duration,width,height,avg_frame_rate','-of','json',str(f)]))
 print(k,meta)
 checks[k]=meta
 checks['sha'][k]=hashlib.sha256(f.read_bytes()).hexdigest()
 assert len(meta['streams'])==(2 if k=='joined' else 1)
 v=meta['streams'][0]
 assert int(v['nb_frames'])==frames and abs(float(v['duration'])*24-frames)<.01 and v['width']==1280 and v['height']==720
 ffhash=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(f),'-map','0:v','-an','-f','framemd5','-']).splitlines()
 return [row.split()[-1] for row in ffhash if not row.startswith(b'#')]
assert checkclip('A',468)+checkclip('B',359)==checkclip('joined',827)
checks['same_decoded_frame_count']=827
cap=cv2.VideoCapture(str(dest/'joined.mp4'));a=[];diff=[];prev=None
while 1:
 ok,im=cap.read()
 if not ok:break
 gray=cv2.cvtColor(cv2.resize(im,(192,108)),cv2.COLOR_BGR2GRAY)
 if prev is not None:diff.append(cv2.absdiff(gray,prev).mean())
 prev=gray
 a.append([gray.mean(),gray.std()])
cap.release();assert len(a)==827
def top(data,n,rev=False):return [(round(int(i)/24,3),round(float(data[i]),2))for i in np.argsort(data)[::-1 if rev else 1][:n]]
print('min detail',top(np.array(a)[:,1],7),'high diff',top(diff,10,1),'low diff',top(diff,6))
checks['worstDifference']=top(diff,10,1)
checks['lowContrast']=top(np.array(a)[:,1],7)
log=sp.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(dest/'joined.mp4'),'-vf','blackdetect=d=0.09,freezedetect=n=-49dB:d=0.34','-af','volumedetect','-f','null','-'],capture_output=True,check=True)
measure=[l for l in log.stderr.decode('utf8',errors='replace').splitlines()if any(k in l for k in ('black_start','freeze_start','max_volume','mean_volume'))]
checks['measure']=measure
print(measure)
checks['sha']['blend']=hashlib.sha256((w/'chase.blend').read_bytes()).hexdigest()
(w/'qc.json').write_text(json.dumps(checks,indent=2),'utf-8')

