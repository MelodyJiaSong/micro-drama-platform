from pathlib import Path
import json,hashlib,sys,time,subprocess,csv,math,gc,statistics,datetime
from PIL import Image, ImageDraw, ImageChops
R=Path(__file__).resolve().parent
W=R.parents[1]; C=W.parents[1]
sys.path.insert(0,str(W))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def emit(path,info):
    with path.open('x',encoding='utf8') as f:json.dump(info,f,ensure_ascii=False,indent=2)
def layout(imgs,nx,w,h,p):
    im=Image.new('RGB',(w*nx,(h+18)*math.ceil(len(imgs)/nx)),(20,29,39))
    draw=ImageDraw.Draw(im)
    for j,(tag,img) in enumerate(imgs):
        x,y=(j%nx)*w,(j//nx)*(h+18)
        thumb=img.copy()
        thumb.thumbnail((w,h),Image.Resampling.LANCZOS)
        im.paste(thumb,(x+(w-thumb.width)//2,y+(h-thumb.height)//2))
        draw.text((x+4,y+h+1),tag,fill=(237,242,250))
    im.save(p,quality=94,subsampling=0)
    print(p.name,flush=True)
from release import checklog, readonly_score, checkproof
import numpy as np
for par in sys.argv[1:]:
    k=int(par)
    u=R/f'k{k}_support07'; c=next((C/'actions').glob(f'k{k}_*')); b=c/'Unity/support07'
    tag=f'blind_floor128_{k}_support07'
    pr=W/'runtime'/tag/'C1Motion'
    proof=pr.parent/f'_internal/performance/renders/proof/k{k}'
    a=json.loads((u/'playback.json').read_text('utf8'))
    assert a['zip']==digest(b/f'k{k}_support07_Unity.zip') and a['manifest']==digest(b/'SHA256SUMS')
    log=checklog(tag,k)
    rec=dict(k=k,zip=a['zip'],sums=a['manifest'],freeze=digest(u/'冻结.md'),proof=str(proof),pr=str(pr),log=str(log),log_sha=digest(log),report=(proof/'reopen.txt').read_text('utf8'),score=readonly_score(k,pr))
    rep=rec['report']
    for needle in ('missing=0','restoreDelta_m=0','coreOff=True','heading_test_deg=42','transitionSamples=184','targetDrift_m=0'):
        assert needle in rep.splitlines()
    print(k,rec['score'],rep,flush=True)
    stats=dict(line.split('=',1) for line in rep.splitlines() if '=' in line)
    assert all(float(stats[k])==0 for k in ('armClamp_m','legStretch_m','spliceArmClamp_m','spliceLegStretch_m'))
    try:rec['autocompare']=checkproof(b,proof)
    except Exception as exc:
        rec['autocompare']=str(exc)
        print('checkproof',exc,flush=True)
    rec['tables']={}
    for t in ('motion.tsv','ground.tsv','contacts.tsv','cameras.tsv','transition.tsv','limbs.tsv'):
        assert digest(b/t)==digest(proof/t),t
        rec['tables'][t]=digest(proof/t)
    rec['imgs']=[];diffs=[];pr_imgs=[]
    for p in sorted((proof/'reopen').glob('*.png')):
        fn=p.name; q=b/('sequence' if fn.startswith('Wide_') else 'angles')/fn
        l,r=digest(p),digest(q)
        result=dict(name=fn,new=l,source=r,px=0,maxdelta=0,coords=[])
        im=Image.open(p).convert('RGB')
        pr_imgs.append((fn,im))
        if l!=r:
            old=Image.open(q).convert('RGB')
            delta=np.abs(np.array(im).astype(np.int16)-np.array(old).astype(np.int16)).max(axis=2)
            coords=np.argwhere(delta>0)
            result.update(px=int(len(coords)),maxdelta=int(delta.max()),coords=[[int(x),int(y),int(delta[y,x])] for y,x in coords[:128]])
            for y,x in coords[:12]:
                x,y=int(x),int(y)
                box=(x-28,y-22,x+28,y+22)
                pair=Image.new('RGB',(336,132))
                pair.paste(old.crop(box).resize((168,132),Image.Resampling.NEAREST),(0,0))
                pair.paste(im.crop(box).resize((168,132),Image.Resampling.NEAREST),(168,0))
                diffs.append((f'{fn} ({x},{y}) {int(delta[y,x])}',pair))
        rec['imgs'].append(result)
        print(fn,result['px'],result['maxdelta'],flush=True)
    assert len(rec['imgs'])==7
    layout(pr_imgs,2,535,300,u/'proof.jpg')
    del pr_imgs
    if diffs:layout(diffs,3,336,132,u/'differences.jpg')
    for group in ('angles','space'):
        cols=3 if group=='angles' else 2
        plots=[]
        for p in sorted((b/group).glob('*.png')):
            im=Image.open(p);im.thumbnail((405,228))
            plots.append((p.name,im.convert('RGB')))
        layout(plots,cols,405,228,u/(group+'.jpg'))
    def table(name):return list(csv.DictReader((proof/name).read_text('utf8').splitlines(),delimiter='\t'))
    cam,mo,gn=table('cameras.tsv'),table('motion.tsv'),table('ground.tsv')
    assert len(cam)==15 and cam[0]['camera']=='01 Wide' and len(mo)==len(gn)==rec['score']['end']+1
    ca=cam[0]
    assert float(ca['ry'])==float(ca['rz'])==0
    pitch=math.radians(float(ca['rx'])); fy=540/math.tan(math.radians(float(ca['vfov'])/2))
    def project(x,y,z):
        x-=float(ca['x']);y-=float(ca['y']);z-=float(ca['z'])
        v=math.cos(pitch)*y+math.sin(pitch)*z
        d=math.cos(pitch)*z-math.sin(pitch)*y
        return round(960+x*fy/d,2),round(540-v*fy/d,2)
    xx=[];gg=[];rows=[]
    for ix,(t,g) in enumerate(zip(mo,gn)):
        assert int(t['frame'])==ix==int(g['U'])
        assert float(t['ms'])==rec['score']['originMs']+ix*20
        px,py=project(*(float(t['root'+c]) for c in 'XYZ'))
        noncloth={k:float(v) for k,v in g.items() if k not in ('U','cloth','rest')}
        lowest=min(noncloth,key=noncloth.get);h=noncloth[lowest]
        gg.append(h)
        row=[ix,px,py,float(t['rootY']),lowest,h,*[float(v) for k,v in g.items() if k!='U']]
        xx.append([px,py]);rows.append(row)
    with (u/'measured.tsv').open('w',encoding='utf8',newline='') as f:
        tw=csv.writer(f,delimiter='\t',lineterminator='\n')
        tw.writerow(['U','pelvis_px','pelvis_py','pelvisY','nearest','dist',*list(gn[0].keys())[1:]])
        tw.writerows(rows)
    rec['contact']=dict(least=min(gg),most=max(gg),transient_air=[j for j,z in enumerate(gg) if z>.001],floor_min=min(min(float(v) for key,v in m.items() if key!='U') for m in gn),cloth_min=min(float(m['cloth']) for m in gn))
    print('minimum-dist-to-floor range',rec['contact'],flush=True)
    for j in ([0,26,55,57,60,63,70,75,80,96] if k==2004 else [0,23,26,32,35,39,43,45,49,51,53,55,58,63,66,81] if k==2006 else [0,43,54,62,71,80,81]):
        print(rows[j])
    emit(u/'verified-unity.json',rec)
