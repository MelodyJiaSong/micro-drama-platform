from pathlib import Path
import sys,cv2,numpy as np, csv
root=Path(__file__).resolve().parent
base=root.parents[1]/'replay'/'baseline'
for arg in sys.argv[1:]:
    name,start,stop,step,tag=arg.split(',')
    f=cv2.VideoCapture(str(base/name/'play.mp4'))
    hz=f.get(5)
    table=list(csv.DictReader((base/name/'scan.csv').read_text().splitlines()))
    msec=np.array([int(x['ms']) for x in table])
    times=np.arange(float(start),min(float(stop),f.get(7)/hz),float(step))
    last=-1
    count=0
    for i,t in enumerate(times):
        frame=round(hz*t)
        if frame<=last or frame-last>95: f.set(1,frame)
        else:
            for j in range(frame-last-1): f.grab()
        ok,img=f.read()
        if not ok: break
        last=frame
        if count%20==0: out=np.zeros((5*220,4*320,3),dtype='uint8')
        x=count%4*320
        y=count%20//4*220
        out[y:y+200,x:x+320]=img[::2,::2]
        row=max(0,np.searchsorted(msec,t*1000,side='right')-1)
        cv2.putText(out,f'{name} {t:.2f} s   <= f{row}',(x+4,y+215),cv2.FONT_HERSHEY_SIMPLEX,.45,(180,250,250),1,cv2.LINE_AA)
        if count%20==19 or i==len(times)-1:
            file=root/f'{name}{tag}{count//20}.png'
            file.write_bytes(cv2.imencode('.png',out,[cv2.IMWRITE_PNG_COMPRESSION,1])[1])
        count+=1
    print(name, count,flush=True)
    f.release()
