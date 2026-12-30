"""作品转码质检及同源证明。逐帧读流、核轨迹和机位。实机与 Unity 的帧标识始终独立。"""
import sys,hashlib,csv,subprocess,json,math,itertools
from pathlib import Path
from datetime import datetime
import numpy as np
import cv2
cv2.setNumThreads(1)
M=Path(__file__).resolve().parent
def sha(f):
    with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def readcsv(f):
    with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def tell(f):
    s=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,duration,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,pix_fmt','-of','json',str(f)],creationflags=subprocess.CREATE_NO_WINDOW)
    data=json.loads(s)['streams']
    if len(data)!=1:raise ValueError(f'{f} tracks {len(data)}')
    return data[0]
def ranges(nums):
    return [[int(g[0]),int(g[-1])] for i, group in itertools.groupby(enumerate(nums),key=lambda v:v[0]-v[1]) if (g:=[a[1] for a in group])]
def scan(path,frames,peak,collect=False):
    meta=tell(path)
    assert meta['codec_type']=='video' and meta['codec_name']=='h264'
    assert meta['r_frame_rate']==meta['avg_frame_rate']=='30/1' and int(meta['nb_frames'])==frames
    assert abs(float(meta['duration'])-frames/30)<.002
    n=0; dark=[];bad=[];holds=[]; contrast=255; v=None;diff=[];excerpts={}
    cap=cv2.VideoCapture(str(path),cv2.CAP_FFMPEG)
    assert cap.isOpened()
    indexed={int(x.stem[1:]):x for x in path.parent.glob('f*.jpg')} if path.stem=='color' else {}
    indexed[peak]=path.parent/('Master.png' if path.stem=='color' else 'white.png')
    errors={}
    try:
        while True:
            ok,frame=cap.read()
            if not ok:break
            rgb=cv2.resize(frame,(320,180),interpolation=cv2.INTER_AREA)
            gray=cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY)
            if gray.mean()<6:dark.append(n)
            if ((rgb[:,:,0]>212)&(rgb[:,:,1]<32)&(rgb[:,:,2]>219)).mean()>.002:bad.append(n)
            contrast=min(contrast,float(gray.std()))
            if v is not None:
                d=cv2.absdiff(v,rgb)
                delta=float(d.mean())
                if d.max()<3:holds.append(n)
                diff.append(delta)
            v=rgb
            if n in indexed:
                photo=cv2.imdecode(np.fromfile(indexed[n],dtype='uint8'),cv2.IMREAD_COLOR)
                err=cv2.absdiff(photo,frame)
                errors[str(n)]=[round(float(err.mean()),4),round(float(np.mean(err>32)),6)]
            if collect and (n%15==0 or n==frames-1):
                excerpts[n]=cv2.resize(frame,(288,162),interpolation=cv2.INTER_AREA)
            n+=1
    finally:cap.release()
    assert not dark and not bad and n==frames and len(indexed)==len(errors)
    return dict(file=path.name,sha256=sha(path),stream=meta,decoded=n,black=dark,broken_material=bad,minStd=round(contrast,4),
                lowChange=ranges(holds),pixelMAE=errors,largeCuts=np.argsort(diff)[-6:].tolist(),maxMAE=max(a[0] for a in errors.values())),excerpts
def metric(path):
    pose=readcsv(path/'pose.csv')
    assert sha(path/'pose.csv')==sha(path/'color.csv')==sha(path/'white.csv')
    n=len(pose)
    assert all(int(v['frame'])==i and abs(float(v['time'])-i/30)<.00005 for i,v in enumerate(pose))
    angles=[sha(path/(v+'.png')) for v in 'Front Side Back ThreeQuarter Top'.split()]
    assert len(set(angles))==len(angles)
    raw=(path/'probe.txt').read_text().splitlines()
    peak=int(raw[-1].split(',')[0])
    sensor=readcsv(path/'contact.csv')
    screen=readcsv(path/'screen.csv')
    assert len(screen)==len(sensor)==n
    minima={};issues={}
    def calc(name,src,condition):
        found=[(float(row[name]),n) for n,row in enumerate(src) if row[name]!='']
        if not found:return
        minima[name]=min(found)
        results=ranges([n for v,n in found if condition(v,n)])
        if results:issues[name]=results
    for key in ['groundR','groundL','coreMargin','headMargin','oppositePalm','tableGap','stepFootGap','spiderMargin','tipY']:
        calc(key,sensor,lambda v,i:v<-.001)
    for key in ['left','bottom','right','top','swordLeft','swordRight','swordTop','swordBottom']:
        calc(key,screen,lambda v,i:v<0 or v>1)
    bones=[]
    for a,b,target in [('rShoulder','rElbow',.321),('lShoulder','lElbow',.321),('rElbow','rPalm',.352),('lElbow','lPalm',.352),('rHip','rKnee',.452),('lHip','lKnee',.452),('rKnee','rFoot',.444),('lKnee','lFoot',.444)]:
        d=[math.sqrt(sum((float(row[a+k])-float(row[b+k]))**2 for k in 'XYZ')) for row in pose]
        bones.append([a,b,target,min(d),max(d)])
    if path.name=='k6001':
        swords=readcsv(path/'swords.csv')
        for idx,count,direction in [(428,16,1),(533,20,-1)]:
            sample=[s for s in swords if int(s['frame'])==idx]
            assert len(sample)==count and all((float(s['tipY'])-float(s['gripY']))*direction>.1 for s in sample)
    records={}
    sheets={}
    for mode in ['color','white']:
        records[mode],sheets[mode]=scan(path/(mode+'.mp4'),n,peak,True)
    frames=[]
    for i in sheets['color']:
        a=np.vstack([sheets[v][i] for v in ('color','white')])
        frames.append(cv2.copyMakeBorder(a,3,3,3,3,cv2.BORDER_CONSTANT,value=(18,25,31)))
    for page in range(0,len(frames),20):
        xx=frames[page:page+20]
        while len(xx)%5:xx.append(np.zeros_like(xx[0]))
        image=np.vstack([np.hstack(xx[j:j+5])for j in range(0,len(xx),5)])
        cv2.imencode('.jpg',image,[cv2.IMWRITE_JPEG_QUALITY,90])[1].tofile(path/f'pair{page//20}.jpg')
    assert records['color']['sha256']!=records['white']['sha256']
    meta=dict(cue=path.name,reviewed=datetime.now().astimezone().isoformat(),driver=(path.parent/'editor.txt').read_text().splitlines()[:4],
              frames=n,last=n-1,peak=peak,fps=30,sameFrameCSV=sha(path/'pose.csv'),swordCSV=sha(path/'swords.csv'),
              contactCSV=sha(path/'contact.csv'),angles=angles,editTest=raw[0],limits=minima,exceptions=issues,bones=bones,tracks=records)
    (path/'quality.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    print(path.name,n,peak,'Δ',*[round(r['maxMAE'],2)for r in records.values()],'exceptions',issues,'long holds',[[(i,j)for i,j in r['lowChange'] if j-i>=10] for r in records.values()],'bone',round(max(max(abs(t-minv),abs(t-maxv)) for a,b,t,minv,maxv in bones),6),flush=True)
if __name__=='__main__':
    path=M/'takes'/sys.argv[1]
    for target in sorted(path.iterdir()):
        if not target.is_dir() or not (target/'white.mp4').is_file():continue
        if len(sys.argv)>2 and target.name not in sys.argv[2:]:continue
        metric(target)
