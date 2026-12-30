"""逐帧复核两次独立打开和导出的差异。只读输入。"""
from pathlib import Path
from quality import sha
import cv2,sys,numpy as np,json
M=Path(__file__).resolve().parent
def test(a,b):
    report={}
    for f in 'pose.csv swords.csv contact.csv screen.csv'.split():
        report[f]=sha(a/f)==sha(b/f)
    for f in 'Master Front Side Back ThreeQuarter Top Contact Detail core bare white'.split():
        fn=f+'.png'
        if not (b/fn).exists():continue
        if sha(a/fn)==sha(b/fn):report[fn]=True;continue
        x,y=[cv2.imdecode(np.fromfile(d/fn,dtype=np.uint8),cv2.IMREAD_UNCHANGED) for d in (a,b)]
        u=cv2.absdiff(x,y);report[fn]=dict(maxdev=int(u.max()),pixels=int((u.max(axis=2)>0).sum()))
    for name in ['color.mp4','white.mp4']:
        if not (b/name).exists():continue
        clip=[cv2.VideoCapture(str(d/name),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]) for d in [a,b]]
        n=0;means=[];maximums=[];different=[]
        while True:
            (ok,x),(ok2,y)=[v.read() for v in clip]
            assert ok==ok2
            if not ok:break
            u=cv2.absdiff(x,y)
            means.append(float(np.mean(u)));maximums.append(int(u.max()))
            if maximums[-1]>0:different.append(n)
            n+=1
        for v in clip:v.release()
        assert n==len((a/'pose.csv').read_text(encoding='utf-8-sig').splitlines())-1
        report[name]=dict(binarySame=sha(a/name)==sha(b/name),compared=n,different=len(different),avgMAE=float(np.mean(means)),maxMAE=max(means),frameMAE=int(np.argmax(means)),peakPixel=max(maximums))
    print(b.name,json.dumps(report),flush=True)
    (b/'comparison.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':
    x,y=sys.argv[1:3]
    for c in sys.argv[3:]:test(M/'takes'/x/c,M/'takes'/y/c)
