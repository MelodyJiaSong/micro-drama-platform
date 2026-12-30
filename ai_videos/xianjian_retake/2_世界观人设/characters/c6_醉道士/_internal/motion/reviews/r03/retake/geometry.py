from playreview import root,M,C,cues,getV
import json,hashlib,csv,numpy as np
from PIL import Image
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def xyz(a):return np.array([[float(row[a+axis]) for axis in 'XYZ'] for row in rows])
def norm(a):return np.linalg.norm(a,axis=1)
def unit(a):return a/norm(a)[:,None]
def dot(a,b):return np.sum(a*b,axis=1)
def span(v):return [round(float(v.min()),6),round(float(v.max()),6)]
def local(v,x,z):return np.column_stack([dot(v,x),v[:,1],dot(v,z)])
def chunks(a):
    x=np.flatnonzero(a)
    return [] if not x.size else [[int(g[0]),int(g[-1])] for g in np.split(x,np.flatnonzero(np.diff(x)>1)+1)]
d={}
for i in cues:
    v=M/'takes'/'r03_open7'/i
    rows=list(csv.DictReader((v/'pose.csv').read_text('utf-8-sig').splitlines()))
    h,fo,r,l,look,neck,rs,ls,elbow,rhi,lhi,rf,lf,rk,lk=map(xyz,['head','focus','rPalm','lPalm','look','neck','rShoulder','lShoulder','rElbow','rHip','lHip','rFoot','lFoot','rKnee','lKnee'])
    up=unit(h-neck-look*.019)
    right=unit(np.cross(look,up))
    mouth=h+look*.091-up*.063
    qx=unit(lhi-rhi)
    qz=np.cross(qx,[0,1,0])
    g=d[i]={}
    g['png']={}
    for src in v.glob('*.png'):
        tgt=getV(i)/src.name
        if sha(src)==sha(tgt):continue
        diff=np.abs(np.asarray(Image.open(tgt)).astype(np.int16)-np.asarray(Image.open(src)))
        g['png'][src.name]=dict(pixels=int(np.count_nonzero(np.max(diff,axis=-1))),maxChannel=int(diff.max()))
    g['offset']=(v/'probe.txt').read_text('utf-8-sig').splitlines()[0]
    g['num']=len(rows)
    g['dropped']=[json.loads((root/(i+'_'+c+'.json')).read_text('utf8'))['dropped'] for c in ('color','white')]
    if i in ('a613','a614'):
        g['rfAbove']=chunks(rf[:,1]>.079001)
        g['lfAbove']=chunks(lf[:,1]>.079001)
        g['bothAbove']=chunks((rf[:,1]>.079001)&(lf[:,1]>.079001))
        g['ankleMin']=span(norm(rf-lf))[0]
        g['kneeMin']=span(norm(rk-lk))[0]
        g['bothKneeDrift']=[span(norm(rk-rhi)),span(norm(rk-rf)),span(norm(lk-lhi)),span(norm(lk-lf))]
        if i=='a614':
            g['palmToOtherHead']=span(norm(r-np.array([-.646,.906,-.375])))[0]
        if i=='a613':
            g['ankle174']=float(norm(rf-lf)[174])
            g['floor174']=(np.array([rf[174,1],lf[174,1]])-.079).round(5).tolist()
            g['landingStepGap']=span(np.array([float(v['stepFootGap']) for v in csv.DictReader((M/'takes'/'r03_open7'/i/'contact.csv').read_text('utf-8-sig').splitlines()) if v['stepFootGap']]))[0]
    if i=='a617':
        g['neckYmm']=float(np.ptp(neck[:,1])*1000)
        g['headYmm']=float(np.ptp(h[:,1])*1000)
    if i=='a618':
        distance=norm(fo-h)
        g['minU']=int(distance.argmin())
        g['minHead']=float(distance.min())
        g['distance81_122']=span(distance[81:123])
        g['angle81_122']=span(np.degrees(np.arccos(np.clip(dot(fo-h,look)/distance,-1,1)))[81:123])
        g['heightY']={u:round(float(fo[u,1]),5) for u in [0,47,56,57,58,60,73,81,99,120,122,173]}
        g['palmAfterLift']=span(norm(r-fo)[60:])
        g['initialStoneClearance']=round(float(fo[0,1]-.039-.315),6)
    if i=='a620':
        dir=unit(r-elbow)
        across=unit(np.cross(dir,-unit(ls-rs)))
        inward=unit(np.cross(dir,across))
        tip=unit(up*(1-1.32*.07)+inward*.10)
        end=r+dir*.019+right*(1.5*.0172)+tip*(.073*.68)+up*.073*.32
        finger=end-mouth
        g['fingerMinusLipLocalSideUpForwardU69']=np.array([dot(finger,right)[69],dot(finger,up)[69],dot(finger,look)[69]]).round(6).tolist()
        g['fingerAbove46_75']=span(dot(finger,up)[46:76])
        g['fingerForward46_75']=span(dot(finger,look)[46:76])
    if i=='a623':
        for k,s in [('R',r),('L',l)]:
            w=local(s-fo,qx,qz)
            g[k+'PalmU144']=w[144].round(6).tolist()
            g[k+'PalmBoxContains']=chunks(np.all(np.abs(w)<[.0965,.0195,.083],axis=1))
            g[k+'PalmSurfaceMinusBoxBottomU0_164']=span(w[:165,1]+.0195+.025)
            g[k+'DistU201']=float(norm(s-fo)[201])
        g['boxEnd']=fo[201].tolist()
    print(i,g,flush=True)
(root/'geometry.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
