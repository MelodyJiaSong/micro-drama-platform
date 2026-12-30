"""复核修改前后同机位原图中的闭板线、床褥受光与地面反差。只量测，不修改影像。"""
import pathlib,hashlib,sys,json,numpy as np
from PIL import Image
R=pathlib.Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_bytes())
def brightness(src):
 with Image.open(src)as f:
  assert f.mode=='RGB'
  return np.asarray(f,dtype=np.float32)@np.array([.2126,.7152,.0722],np.float32)
def area(img,bounds):
 h,w=img.shape
 x,y,a,b=bounds
 clip=img[round(y*h):round(b*h),round(x*w):round(a*w)]
 return [round(float(x),2)for x in np.quantile(clip,(.1,.5,.9,.99))]
def seam(target,base,start,end):
 h,w=base.shape;assert target.shape==base.shape
 u,v=start;a,b=end
 y=np.arange(round(v*h),round(b*h))
 predicted=np.rint(w*(u+(y/h-v)*(a-u)/(b-v))).astype(int)
 def rows(image):
  return image[y[:,None],predicted[:,None]+np.arange(-22,23)[None,:]]
 orig=rows(base);new=rows(target)
 # Locate the former line within the original 18-pixel search band.
 idx=np.argmin(orig[:,13:32],axis=1)+13
 def stats(im):
  contact=np.median(im[np.arange(len(idx))[:,None],idx[:,None]+np.arange(-1,2)[None,:]],axis=1)
  flanks=np.median(np.column_stack([im[:,:8],im[:,-8:]]),axis=1)
  return dict(rows=len(idx),medianEdge=round(float(np.median(contact)),2),medianSurround=round(float(np.median(flanks)),2),medianLoss=round(float(np.median(flanks-contact)),2),strongRows=int((flanks-contact>20).sum()))
 return dict(fromUV=start,toUV=end,prior=stats(orig),current=stats(new))
def compare(v):
 old=R/'m36';new=R/v;profile={'source':sha(pathlib.Path(__file__)),'prior':sha(old/'yuhang_689.blend'),'project':sha(new/'yuhang_689.blend'),'rooms':{},'lines':{}}
 for k,ends in [('cut',[(.786,.215),(.659,.846)]),('story',[(.724,.522),(.489,.878)])]:
  group=[d/'inspection/insert_yuhang' for d in (old,new)]
  old_record,new_record=[read(d/'rays.json')for d in group]
  src,dst=(d/(k+'.jpg')for d in group)
  report=seam(brightness(dst),brightness(src),*ends)
  report.update(currentImage=sha(dst),priorImage=sha(src),oldView=sha(group[0]/'rays.json'),newView=sha(group[1]/'rays.json'))
  for proof,image in [(old_record,src),(new_record,dst)]:
   assert sha(image)==proof['images'][k]
  for a,b in zip(old_record['framing'][k]['frames'],new_record['framing'][k]['frames'],strict=True):
   assert a['angle']==b['angle']and [p[:2]for p in a['points']]==[p[:2]for p in b['points']]
  print('seam',k,report['prior'],report['current'],flush=True)
  profile['lines'][k]=report
 for name,rect in [('front',[.117,.844,.53,.989]),('side',[.072,.834,.838,.982]),('wide',[.128,.786,.684,.987]),('bedside',[.296,.594,.659,.824]),('headboard',[.164,.415,.633,.656])]:
  paths=[s/'inspection/house_yuhang'/('sickbed_'+name+'.jpg')for s in [old,new]]
  data=[dict(src=sha(s),quantiles=area(brightness(s),rect))for s in paths]
  print(name,[r['quantiles']for r in data])
  profile['rooms'][name]=dict(bounds=rect,prior=data[0],current=data[1])
 dest=new/'camera_comparison.json'
 if dest.exists():assert read(dest)==profile
 else:dest.write_text(json.dumps(profile,ensure_ascii=False,indent=2)+'\n','utf8')
if __name__=='__main__':compare(sys.argv[1])

