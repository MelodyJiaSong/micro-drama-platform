from sharp import *
import numpy as np
out=w/'redrawn';out.mkdir(exist_ok=True)
def split(key):
 src=folder/(key+'.png')
 chk=out/(key+'.json')
 if not src.exists() or recorded(chk):return
 tile=batches[key]
 im=np.asarray(Image.open(src).convert('RGB'),dtype=np.float32)
 H,W=im.shape[:2]
 def edge(axis,l):
  if axis==1 and len(tile)<4 or len(tile)==1:return [0,l]
  d=np.abs(np.diff(im,axis=axis)).mean(axis=2)
  curve=d.mean(axis=1-axis)+np.percentile(d,50,axis=1-axis)
  idx=l//2;window=int(l*.08)
  cut=idx-window+int(curve[idx-window:idx+window].argmax())+1
  return [0,cut,l]
 xs,ys=edge(1,W),edge(0,H)
 result={};args=[]
 for i,r in enumerate(tile):
  x=i%(len(xs)-1);y=i//(len(xs)-1)
  wd,ht=xs[x+1]-xs[x]-12,ys[y+1]-ys[y]-12
  sc=min(wd//16,ht//9)
  a,b=(xs[x]+xs[x+1]-16*sc)//2,(ys[y]+ys[y+1]-9*sc)//2
  name=Path(r['image']).stem;dest=out/(name+'.png')
  args+=['-map','0:v','-vf',f'crop={16*sc}:{9*sc}:{a}:{b}','-frames:v',1,'-threads',1,dest]
  result[name]=[16*sc,9*sc,a,b]
 ff('-i',src,*args)
 save(chk,dict(dims=[W,H],x=xs,y=ys,tiles=result))
def proof(files,tag,cols,width,height):
 dest=w/'qc'/tag;dest.mkdir(exist_ok=True,parents=True)
 manifest=dest/'order.json'
 save(manifest,[str(f) for f in files])
 listing=dest/'concat.txt'
 listing.write_text(''.join("file '"+Path(f).resolve().as_posix().replace("'","'\\''")+"'\nduration 0.1\n"for f in files),encoding='utf8')
 def resize(t):
  idx,f=t
  d1=dest/f'{idx:03}.jpg'
  if not d1.exists() or Path(f).stat().st_mtime>d1.stat().st_mtime or tag.startswith('old'):
   ff('-i',f,'-vf',f'scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2','-pix_fmt','yuvj420p','-q:v',3,d1)
 with concurrent.futures.ThreadPoolExecutor(6)as pool:list(pool.map(resize,enumerate(files)))
 ff('-start_number',0,'-i',dest/'%03d.jpg','-vf',f'tile={cols}x{(len(files)+cols-1)//cols}:padding=2','-frames:v',1,'-q:v',2,w/(tag+'.jpg'))
if __name__=='__main__':
 if sys.argv[1]=='old':
  for n in range(1,5):
   f=[root/k['image'] for i in read(p/f'ep{n:02}_arc_v3/audio_preview.json')['items']if int(i['chapter'][1:])<48 for k in i['frames']]
   for g in range(0,len(f),96):proof(f[g:g+96],f'old{n}_{g}',8,156,88)
 else:
  with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(split,batches))
  a={f.stem:read(f)for f in InternalArchive.glob(out,'*.json')}
  print(len(a),[(k,x['dims'],x['x'],x['y'])for k,x in a.items()if min(q[0]for q in x['tiles'].values())<740 or abs(x['y'][1]*2-x['dims'][1])>30 and len(x['y'])>2])
  if len(sys.argv)>2:
   group=list(sorted(k for k in a if int(k[-2:])in list(map(int,sys.argv[2:]))))
   print(group)
   proof([folder/(k+'.png')for k in group],'set'+sys.argv[2],3,386,218)
