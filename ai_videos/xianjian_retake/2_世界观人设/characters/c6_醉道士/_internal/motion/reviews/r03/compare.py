from playreview import root,M,C,cues,getV
import cv2,numpy as np,csv,json,hashlib
from PIL import Image,ImageDraw
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def tile(pics,ncols,w,h,out):
    dst=Image.new('RGB',(ncols*w,(h+15)*((len(pics)+ncols-1)//ncols)))
    draw=ImageDraw.Draw(dst)
    for n, (src,lab) in enumerate(pics):
        im=src if isinstance(src,Image.Image) else Image.open(src).convert('RGB')
        im.thumbnail((w,h))
        x=n%ncols*w
        y=n//ncols*(h+15)
        dst.paste(im,(x+(w-im.width)//2,y))
        draw.text((x,y+h),lab)
    dst.save(root/(out+'.jpg'),quality=92)
marks={'a612':[0,22,31,52,73,87,92,110,136,157,175,188,194,197],'a613':[0,36,65,101,124,135,141,148,151,153,160,171,175,185],'a614':[0,27,52,68,86,100,105,113,123,135,149,157,177,182],'a617':[0,9,18,27,37,51,58,67,76,87,95,106,119,131],'a618':[0,21,42,47,49,52,55,60,74,94,99,110,142,173],'a620':[0,13,31,45,54,63,69,78,90,104,117,133,151,164],'a623':[0,33,67,85,116,135,144,157,165,176,187,201,223,260]}
receipts={}
for cue in cues:
    d=getV(cue)
    verify=M/'takes'/'r03_open'/cue
    ref=M/'takes'/'v006'/cue
    legacy=list((d.parents[1]).glob('G*.png'))
    imgs=[d/(q+'.png') for q in ('Front','Side','Back','ThreeQuarter','Top','Master','Detail','Contact','bare','core','white','analysis')]
    cams=[(f,f.stem) for f in imgs]
    tile(cams,3,404,230,cue+'cams')
    own=sorted([p for p in verify.iterdir() if p.suffix in ('.jpg','.png')])
    if own:tile([(f,f.stem) for f in own],min(3,len(own)),400,225,cue+'open')
    print(cue,[(p.name,Image.open(p).size) for p in legacy],[p.name for p in verify.iterdir()],flush=True)
    files=[*legacy,*imgs,d.parents[2]/(cue+'.md'),*d.glob('*.mp4'),*ref.glob('*.csv'),*[p for p in verify.iterdir() if p.is_file()]]
    receipts[cue]={f.relative_to(C).as_posix():sha(f) for f in files}
    print('equality',[(p.name,sha(p)==sha(ref/p.name)) for p in verify.iterdir() if (ref/p.name).is_file()])
    vf=[]
    for ver in ('color','white'):
        f=d/(ver+'.mp4')
        dec=cv2.VideoCapture(str(f))
        fps=dec.get(5)
        total=0
        while True:
            ok,frame=dec.read()
            if not ok:break
            if total in marks[cue]:vf.append((Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)),ver+' U'+str(total)))
            total+=1
        dec.release()
        assert total==marks[cue][-1]+1 and fps==30
        watch=json.loads((root/(cue+'_'+ver+'.json')).read_text())
        assert watch['sha256']==sha(f) and watch['ended'] and watch['rate']==1
    tile([spl for j in range(14) for spl in (vf[j],vf[j+14])],4,330,186,cue+'pair')
    table=list(csv.DictReader((ref/'pose.csv').read_text().splitlines()))
    def xyz(label):return np.array([[float(row[label+q]) for q in 'XYZ'] for row in table])
    def norm(a):return np.linalg.norm(a,axis=1)
    rf,lf,r,l,h,focus=map(xyz,['rFoot','lFoot','rPalm','lPalm','head','focus'])
    delta=np.min(np.stack([rf[:,1],lf[:,1]]),axis=0)-.079
    print('air max',delta.max(),np.where(delta>.005)[0],'ankle min',np.round(norm(rf-lf).min(),4),np.argmin(norm(rf-lf)),'palm min',np.round(norm(r-l).min(),4),np.argmin(norm(r-l)))
    if cue in ('a618','a620','a623','a612'):
        print('u|focus-rPalm|focus-lPalm|focus-head|focus Y',[(u,*np.round([norm(focus-r)[u],norm(focus-l)[u],norm(focus-h)[u],focus[u,1]],3).tolist()) for u in marks[cue]])
(root/'evidence.json').write_text(json.dumps(receipts,indent=2,ensure_ascii=False),encoding='utf-8')
tile([(C/'_internal'/'J43_selected'/p,p) for p in ('identity.png','J43_views.png')],1,860,410,'look')
