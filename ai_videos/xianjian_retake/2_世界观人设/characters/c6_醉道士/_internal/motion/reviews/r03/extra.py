from playreview import root,M,C,cues,getV
import sys,hashlib,numpy as np,json,csv
sys.path.insert(0,str(M))
from scan import open_take,plate
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def xyz(a):return np.array([[float(row[a+axis]) for axis in 'XYZ'] for row in rows])
def norm(a):return np.linalg.norm(a,axis=1)
def unit(a):return a/norm(a)[:,None]
def dot(a,b):return np.sum(a*b,axis=1)
def geo():
    for cue in ['a612','a618','a620','a623']:
        global rows
        rows=list(csv.DictReader((M/'takes'/'r03_open'/cue/'pose.csv').read_text().splitlines()))
        h,fo,r,l,look,neck,rs,ls,elbow,rhi,lhi=map(xyz,['head','focus','rPalm','lPalm','look','neck','rShoulder','lShoulder','rElbow','rHip','lHip'])
        up=unit(h-neck-look*.019)
        right=unit(np.cross(look,up))
        mouth=h+look*.091-up*.063
        qx=unit(lhi-rhi)
        qz=np.cross(qx,[0,1,0])
        if cue=='a618':
            print('head',cue)
            for i in (78,83,91,94,99,110):
                print(i, np.round((fo-h)[i],5), round(norm(fo-h)[i],5),round(dot(fo-h,look)[i],4),round(norm(r-h)[i],4))
        if cue=='a620':
            chestX=unit(ls-rs)
            vv=neck-(rs+ls)*.5
            chestY=unit(.092*vv+.006*np.cross(chestX,vv))
            dir=unit(r-elbow)
            across=unit(np.cross(dir,-chestX))
            inward=unit(np.cross(dir,across))
            fwd=unit(.36*dir+.64*chestY)
            tip=unit(fwd*(1-1.32*.07)+inward*.10)
            for j in (0,1):
                ext=.073+.007*np.sin(j*1.8)
                t=r+dir*.019+across*((1.5-j)*.0172)+tip*(ext*.68)+fwd*ext*.32
                for i in (63,69,72):
                    print('tip',j,'U',i,'mouth',np.round(mouth[i],4),'tip',np.round(t[i],4),'distance',round(norm(t-mouth)[i],5),'above local',round(dot(t-mouth,up)[i],4))
        if cue=='a612':
            print('pot spout relative to center Y',.081*np.cos(np.radians(38))-.105*np.sin(np.radians(38)))
        if cue=='a623':
            for s in (r,l):
                offs=s-fo
                box=np.stack((dot(offs,qx),offs[:,1],dot(offs,qz)),axis=-1)
                gap=norm(np.maximum(0,np.abs(box)-[.0965,.0195,.083]))
                print('U | palm relative to box | outside',[(i,box[i].round(3).tolist(),float(np.round(gap[i],4))) for i in (0,33,67,85,116,135,144,165,176)])
geo()
sources={'drink':[80,138,141,150,165,178,229,258,293,320,354,420,525,540,585,640],
         'teach':[956,974,995,1004,1096,1102,1200,1217],
         'forest':[1984,1991,1993,1998,2001,2002,2003,2005,2019,2030,2069,2081],
         'warning':[95,105,117,141,157,173,202,208],
         'gift':[1535,1548,1587,1599,1603,1607,1628,1820,1844,1866,1894,1902]}
ev={}
for n,ids in sources.items():
    if not (M/'replay'/'r03extra'/n/'scan.csv').exists():continue
    base=open_take('baseline',n);rep=open_take('r03extra',n)
    targets=[]
    for u in ids:
        ts=int(base.ts[u])+1500
        idx=int(rep.at(ts))
        vec=base.frame(u)[:,:,:3]
        best=min((int(np.count_nonzero(rep.frame(j)[:,:,:3]!=vec)),abs(int(rep.ts[j])-ts),j) for j in range(max(idx-4,0),min(rep.n,idx+5)))
        targets.append(dict(raw=u,replay=best[2],changeMs=int(rep.ts[best[2]])-int(base.ts[u]),differentChannels=best[0]))
    print(n,base.n,rep.n,[k['replay'] for k in targets],max(k['differentChannels'] for k in targets))
    ev[n]=dict(targets=targets,baseline=sha(base.loc/'frames.dat'),replay=sha(rep.loc/'frames.dat'),receipt=sha(rep.loc/'receipt.json'))
    plate(rep,[k['replay'] for k in targets],root/(n+'extra.png'))
    base.close();rep.close()
(root/'extra.json').write_text(json.dumps(ev,indent=2),encoding='utf8')
