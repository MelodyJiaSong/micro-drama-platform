from pathlib import Path
import sys,os,hashlib,json,subprocess as sp,shutil,copy,collections
F=Path(__file__).resolve().parent.relative_to(Path.cwd());I=F.parent;W=I/'lotus_take126';H=I/'lotus_pass125';E=I.parents[1];D=E.parents[1]
P=E/'previews/ep03_lotus_pass125';Z=E/'previews/ep03_lotus_photo127'
Q=Path('specs/development/ai_video_management/_internal/eval_suite')
def read(path):return json.loads(Path(path).read_bytes())
def dump(p,d):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 t=p.with_suffix('.tmp127');t.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8');t.replace(p)
def sha(p):
 with Path(p).open('rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()
doc=read(P/'preview.json');gs=doc['seedance']['groups']
def sheet(files,name,n=5,width=235):
 import cv2,numpy as np
 h=round(width*9/16);images=[]
 for label,f in files:
  img=cv2.imdecode(np.fromfile(f,dtype=np.uint8),cv2.IMREAD_COLOR);z=cv2.resize(img,(width,h),interpolation=cv2.INTER_AREA)
  cv2.rectangle(z,(0,0),(max(33,len(str(label))*8),16),(12,12,12),-1)
  cv2.putText(z,str(label),(2,12),0,.42,(238,247,244),1,cv2.LINE_AA);images.append(z)
 while len(images)%n:images.append(images[0]*0)
 cv2.imwrite(str(F/(name+'.jpg')),np.vstack([np.hstack(images[j:j+n])for j in range(0,len(images),n)]),[cv2.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':
 a=D/'2_世界观人设/background/xianling';pool={}
 for file in sorted(a.glob('palace_v3/*/*.png')):pool[file.parent.name]=str(file)
 for file in sorted(a.glob('palace_v2/*/*.png')):pool['2'+file.parent.name]=str(file)
 for file in sorted((D/'2_世界观人设/background/yuhang').glob('bg1[89]*/*.png')):pool[file.parent.name[:4]]=str(file)
 old=read(E/'previews/ep03_lotus_take115/preview.json')
 for i,g in enumerate(old['seedance']['groups']):
  for x in g['inputs']:
   if x['sha256'][:5]in ['8720a','27df0','a7c33','b2096','cd7fd','ce1cd','366ef']:pool[x['sha256'][:5]]=x['path']
 dump(F/'pool.json',pool);sheet(pool.items(),'assets',6,193)
 print(doc['pairedPreview'],list(read(P/'_internal/calibration.json')))
 print([(x.name,len(list(x.glob('**/*.jpg'))))for x in [I/'lotus2',I/'lotus110',I/'lotus_seed119']])
 print(read(H/'anim.json')[0][:12])
