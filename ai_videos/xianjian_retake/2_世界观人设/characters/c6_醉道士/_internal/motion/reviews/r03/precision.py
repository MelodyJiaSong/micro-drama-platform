from playreview import root,M,C,cues,getV
from pathlib import Path
import json,numpy as np,hashlib,sys,csv
from PIL import Image
sys.path.insert(0,str(M))
from scan import open_take,plate
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def xyz(a):return np.array([[float(row[a+axis]) for axis in 'XYZ'] for row in rows])
def norm(a):return np.linalg.norm(a,axis=1)
sources={'drink':[80,138,141,142,150,165,171,178,229,258,293,320,354,420,525,540,549,585,621,640],
         'teach':[956,974,995,1004,1096,1102,1200,1217],
         'forest':[1984,1991,1993,1998,2001,2002,2003,2005,2019,2030,2069,2081],
         'warning':[95,105,117,141,157,173,202,208],
         'gift':[1535,1548,1587,1599,1603,1607,1628,1820,1844,1866,1894,1902],
         'altar':[446,448,484,493,744,753,756,758]}
d={}
if len(sys.argv)==1:
    for n,ids in sources.items():
        f=open_take('baseline',n)
        plate(f,ids,root/(n+'raw.png'))
        f.close()
    for cue in cues:
        verify=M/'takes'/'r03_open'/cue
        ref=M/'takes'/'v006'/cue
        rows=list(csv.DictReader((verify/'pose.csv').read_text().splitlines()))
        h,fo,r,l,look,rf,lf,k=map(xyz,['head','focus','rPalm','lPalm','look','rFoot','lFoot','rKnee'])
        distance=norm(fo-h)
        angle=np.degrees(np.arccos(np.clip(np.sum(look*(fo-h),axis=1)/distance,-1,1)))
        source=[ref/'pose.csv',ref/'color.csv',ref/'white.csv',verify/'pose.csv']
        same=len(set(sha(a) for a in source))==1
        contact=list(csv.DictReader((verify/'contact.csv').read_text().splitlines()))
        margins={n:round(min(float(v[n]) for v in contact if v[n]),5) for n in contact[0] if any(v[n] for v in contact) and n not in ('frame','visible','volumes')}
        assert same and len(rows)==len(contact)
        d[cue]=dict(frames=len(rows),matchesPoseColorWhiteCopy=same,margin=margins,pose=sha(source[0]),master=sha(getV(cue)/'Master.png'),color=sha(getV(cue)/'color.mp4'),white=sha(getV(cue)/'white.mp4'),plate=sha(next(getV(cue).parents[1].glob('G*.png'))),doc=sha(getV(cue).parents[2]/(cue+'.md')))
        print(cue,'same',same,'margins',margins)
        if cue=='a613':
            for u in range(171,177):print(cue,u,'xyz',rf[u],lf[u],'d',norm(rf-lf)[u], 'minY',min(rf[u,1],lf[u,1])-.079)
        if cue=='a614':
            print('palm to partner head',norm(r-np.array([-.646,.906,-.375])).min())
        if cue=='a617':
            a=np.array(Image.open(getV(cue)/'Master.png')).astype(float)
            b=np.array(Image.open(verify/'Master.png')).astype(float)
            print('master',a.shape,b.shape,np.max(abs(a-b)),np.mean(abs(a-b)),np.sum(np.max(abs(a-b),axis=2)>0))
            v=np.array(Image.open(verify/'Detail.png'))
            print('Detail',np.min(v,axis=(0,1)),np.max(v,axis=(0,1)),np.std(v,axis=(0,1)))
            print('neck span',np.ptp(xyz('neck'),axis=0),'head span',np.ptp(h,axis=0))
        if cue=='a618':
            print('sphere overlap bounding',np.where(distance<.123)[0], 'closest',np.argmin(distance),distance.min())
            print('face angle',[(u,round(distance[u],4),round(angle[u],1),round(norm(r-h)[u],4),round(fo[u,1],4)) for u in [74,78,83,87,90,94,99,110,120,130,142]])
        if cue=='a620':
            print('palm eye line',[(u,round(distance[u],4),round(angle[u],1),round((fo-h)[u,1],4)) for u in [45,54,63,69,72,78,81,83]])
        if cue=='a623':
            print('movement',fo[[144,165,201]])
    (root/'numeric.json').write_text(json.dumps(d,indent=2),encoding='utf8')
else:
    for n,ids in sources.items():
        if not (M/'replay'/'r03extra'/n/'scan.csv').exists():continue
        base=open_take('baseline',n);rep=open_take('r03extra',n)
        dif=[]
        targets=[int(i) for i in ids]
        for u in ids:
            if u>=rep.n:break
            dif.append((u,int(rep.ts[u])-int(base.ts[u]),int(np.count_nonzero(rep.frame(u)[:,:,:3]!=base.frame(u)[:,:,:3]))))
        print(n,base.n,rep.n,dif)
        plate(rep,[i for i in targets if i<rep.n],root/(n+'extra.png'))
        base.close();rep.close()
