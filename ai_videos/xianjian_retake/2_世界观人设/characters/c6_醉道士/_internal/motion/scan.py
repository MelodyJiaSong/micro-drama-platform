"""原始事件时钟全幅逐帧扫描、连续无声审片、实机证据图。帧号从 F0 起。"""
from take import HOME, HOME_R, REC, ROOT, digest, save
import argparse
import csv
import json
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2
import frames
os.chdir(ROOT)
cv2.setNumThreads(1)
def open_take(batch, key):
    return frames.Frames(HOME_R/batch/key)

def scan(f):
    p=f.loc/'scan.csv'
    black=[]
    wide=[]
    scat=[]
    pulses=[]
    prev=None
    old=None
    with p.open('w',encoding='ascii',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['frame','ms','delta_ms','scene','x','y','changed_px','ratio','left','top','width','height','components','flash','mean'])
        for i in range(f.n):
            a=f.frame(i)[:,:,:3].copy()
            g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
            luminance=float(g.mean())
            if luminance<1.2:black.append(i)
            d=cv2.absdiff(a,prev) if prev is not None else a
            mask=cv2.inRange(d,(0,0,0),(12,12,12))
            mask=cv2.bitwise_not(mask)
            n=cv2.countNonZero(mask)
            x,y,dx,dy=cv2.boundingRect(mask)
            cnt=cv2.connectedComponents(mask)[0]-1
            pulse=int(bool(old is not None and n>12000 and cv2.countNonZero(cv2.inRange(cv2.absdiff(a,old),(0,0,0),(15,15,15)))>53500))
            if n>30000:wide.append(i)
            if pulse:pulses.append(i)
            if cnt>30 and n<15000:scat.append(i)
            w.writerow([i,f.ts[i],f.ts[min(i+1,f.n-1)]-f.ts[i],*f.rows[i,2:5],n,round(n/64000,5),x,y,dx,dy,cnt,pulse,round(luminance,3)])
            old=prev
            prev=a
    save(f.loc/'scan.json',dict(frames=f.n,ms=[int(f.ts[0]),int(f.ts[-1])],raw=digest(f.loc/'frames.dat'),measurements=digest(p),wide=wide,black=black,scattered=scat,pulses=pulses))
    print(f.loc.name,f.n,int(f.ts[0]),int(f.ts[-1]),'wide',len(wide),'black',len(black),'pulses',len(pulses),flush=True)

def video(f):
    d=f.loc
    r=json.loads((d/'receipt.json').read_text('utf8'))
    cap=max(r['final']['ms'],int(f.ts[-1])+20)
    out=d/'play.mp4'
    tmp=d/'play.part.mp4'
    args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s','320x200','-r','50','-i','pipe:0','-vf','scale=640:400:flags=neighbor','-c:v','libx264','-threads','3','-preset','veryfast','-g','50','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(tmp)]
    with subprocess.Popen(args,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        for ms in range(0,cap,20):
            proc.stdin.write(f.frame(f.at(ms)).tobytes())
        proc.stdin.close()
        assert proc.wait()==0
    tmp.replace(out)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate,codec_type,nb_frames,duration','-of','json',out]))
    assert len(info['streams'])==1 and int(info['streams'][0]['nb_frames'])==(cap+19)//20
    save(d/'video.json',dict(sha256=digest(out),file=out.name,source=r['hashes']['frames.dat'],stream=info['streams'][0],raw_pts='scan.csv',sampling='50 Hz 最近已显示帧。0ms 到首帧沿用首画面，不插值。无音轨，SDLPAL 事件日志仅记声音编号。'))

def plate(f,ns,name,cols=4,scale=1,descriptions=None):
    w,h=320*scale,200*scale
    gap=6
    hh=26 if not descriptions else 42
    img=Image.new('RGB',(cols*(w+gap)+gap,((len(ns)+cols-1)//cols)*(h+gap+hh)+gap),(22,28,31))
    dr=ImageDraw.Draw(img)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',16)
    if descriptions: font_cn=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15)
    for i,n in enumerate(ns):
        x=gap+(i%cols)*(w+gap);y=gap+(i//cols)*(h+gap+hh)
        img.paste(f.still(int(n)).resize((w,h),Image.Resampling.NEAREST),(x,y))
        dr.text((x+3,y+h+3),f'{f.loc.name.upper()}   F{n:04d}    {f.ts[n]/1000:07.3f} s',font=font,fill='#CFE4D7')
        if descriptions:dr.text((x+3,y+h+20),descriptions[i],font=font_cn,fill='#f5d092')
    name.parent.mkdir(parents=True,exist_ok=True)
    img.save(name)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('batch');ap.add_argument('keys',nargs='+');ap.add_argument('--video',action='store_true')
    ap.add_argument('--no-scan',action='store_true')
    ap.add_argument('--frames',type=str)
    ap.add_argument('--name',type=str,default='proof')
    ap.add_argument('--cols',type=int,default=4)
    args=ap.parse_args()
    for k in args.keys:
        f=open_take(args.batch,k)
        try:
            if not args.no_scan and not (f.loc/'scan.json').exists():scan(f)
            if args.video and not (f.loc/'video.json').exists():video(f)
            if args.frames:
                nums=[]
                for n in args.frames.split(','):
                    if ':' in n:nums.extend(range(*map(int,n.split(':'))))
                    elif n.startswith('t'): nums.append(f.at(int(n[1:])))
                    else: nums.append(int(n))
                plate(f,nums,f.loc/(args.name+'.png'),args.cols)
        finally:f.close()
