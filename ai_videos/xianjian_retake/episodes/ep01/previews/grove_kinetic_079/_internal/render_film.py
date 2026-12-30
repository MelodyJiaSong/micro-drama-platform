"""Render actual 60 fps animation. Every shutter sample re-evaluates the 3D rig."""
from screen import *
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp, json
from datetime import datetime
import shutil

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--width',type=int,default=2400)
    ap.add_argument('--ss',type=float,default=1.45)
    ap.add_argument('--shadow',type=int,default=4096)
    ap.add_argument('--spp',type=int,default=4)
    ap.add_argument('--name',default='master')
    ap.add_argument('--style',default='film',choices=['film','wide','high'])
    ap.add_argument('--from-frame',type=int,default=0)
    ap.add_argument('--until',type=int,default=1080)
    ap.add_argument('--shutter',type=float,default=.0079)
    ap.add_argument('--quick',action='store_true')
    args=ap.parse_args()
    w,h=args.width,round(args.width*.45)
    assert w%2==0 and h%2==0
    meta=vars(args).copy()
    files=['screen.py','motion.py','fight.py','geo.py','lens.py','paint.py','robe.py','grove.py','spirit.py','studio.py','players.py','portrait.py','atmosphere.py','scene.vert','scene.frag','render_film.py']
    meta['code']={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in files}
    meta.pop('until');meta.pop('from_frame')
    qkey=hashlib.sha256(json.dumps(meta,sort_keys=True).encode()).hexdigest()[:10]
    dst=OUT/(args.name+'_'+qkey)
    dst.mkdir(exist_ok=True)
    (dst/'settings.json').write_text(json.dumps(meta,indent=2))
    (OUT/(args.name+'.txt')).write_text(dst.name)
    rd=init(w,h,args.ss,args.shadow)
    started=clock.time()
    cv2.setNumThreads(1)
    if args.quick:
        proc=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','7','-preset','veryfast','-crf','16','-g','60','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',str(dst/'motion.mp4')],stdin=sp.PIPE)
    def save_frame(i,img):
        fn=dst/f'{i:05d}.png'
        tmp=dst/f'writing{i:05d}.png'
        assert cv2.imwrite(str(tmp),img[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
        tmp.replace(fn)
    n=0;futures=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i in range(args.from_frame,min(round(FPS*DURATION),args.until)):
            if not args.quick and (dst/f'{i:05d}.png').is_file():continue
            t=i/FPS
            dense=(2.82<t<3.54 or 3.71<t<4.93 or 5.56<t<6.2 or 6.64<t<7.17 or 7.41<t<8.72 or 11.59<t<12.77 or 13.726<t<14.28)
            samples=args.spp
            if args.spp>=3 and dense:samples+=2
            if args.spp>=3 and (13.842<t<14.031 or 5.74<t<5.97 or 6.782<t<6.98):samples+=3
            if args.spp>=4 and (t<.365 or 8.93<t<9.57 or 16.483<t<18.):samples-=1
            img=picture(rd,t,args.style,samples,shutter=args.shutter)
            if args.quick:
                proc.stdin.write(img)
            else:
                futures.append(pool.submit(save_frame,i,img))
                if len(futures)>6:futures.pop(0).result()
            n+=1
            if n%30==0 or n==1:
                d=clock.time()-started
                print(f'{args.name} {i+1}/{args.until} | {d:.1f} s | {n/d:.2f} fps | ETA {(args.until-i-1)*d/n:.1f} s',flush=True)
        for f in futures:f.result()
    if args.quick:
        proc.stdin.close()
        assert proc.wait()==0
    print(dst.name,'complete',n,'frames',round(clock.time()-started,2),flush=True)
if __name__=='__main__':main()
