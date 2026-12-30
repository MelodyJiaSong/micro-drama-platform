from stage import *
import subprocess as sp
from pathlib import Path
import time
import hashlib,json
# Use a single-channel surface, preserving true monochrome through the MP4.
def film(name='motion',w=1280,ss=1.47,samples=3,mode='track',quiet=False):
    height=w//2
    rd=init(w,height,ss)
    start=time.perf_counter()
    fps=FPS
    frames=round(END*fps)
    out=OUT/(name+'.mp4')
    renderKey=hashlib.sha256(b''.join((HERE/f).read_bytes() for f in ('stage.py','geo.py','body.py','sculpt.py','choreo.py','targets.py','exchange.py','vines.py','render.py','export.py'))).hexdigest()
    target=OUT/(name+'.part.mp4')
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-s:v',f'{w}x{height}','-pix_fmt','gray','-framerate',str(fps),'-i','-',
         '-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,lutyuv=u=128:v=128','-an','-c:v','libx264','-threads','8','-crf','15','-preset','fast','-g','60',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(target)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for i in range(frames):
            t=i/fps
            # Extra shutter samples on the fastest passing blades and whips.
            s=samples
            if samples>=2 and any(a<t<b for a,b in [(1.763,2.384),(3.17,3.84),(4.684,5.303),(5.867,6.469),(8.774,9.877),(10.577,11.119),(11.568,11.985),(12.52,12.94),(15.03,16.01),(16.501,16.977),(17.665,17.998),(19.655,20.172),(21.,21.431),(22.392,22.993),(23.46,24.247),(24.634,25.11),(26.328,26.762),(27.757,28.052),(29.25,29.531),(37.386,37.986),(38.60,39.158),(39.883,40.475)]):
                s+=2
            image=picture(rd,t,mode,s,True,.00674)
            proc.stdin.write(image)
            if not quiet and (i+1)%120==0:
                elapsed=time.perf_counter()-start
                print(name,i+1,frames,'time',round(elapsed,1),'remain',round(elapsed*(frames-i-1)/(i+1),1),flush=True)
    finally:
        proc.stdin.close()
        code=proc.wait()
    assert not code
    target.replace(out)
    (OUT/(name+'.json')).write_text(json.dumps(dict(version=renderKey,style=mode,frames=frames,width=w,ss=ss,spp=samples,file_hash=hashlib.sha256(out.read_bytes()).hexdigest())))
    print('completed',out,round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--mode',default='track')
    ap.add_argument('--name',default='motion')
    ap.add_argument('--ss',type=float,default=1.47)
    ap.add_argument('--spp',type=int,default=3)
    ap.add_argument('--width',type=int,default=1280)
    args=ap.parse_args()
    film(args.name,args.width,args.ss,args.spp,args.mode)
