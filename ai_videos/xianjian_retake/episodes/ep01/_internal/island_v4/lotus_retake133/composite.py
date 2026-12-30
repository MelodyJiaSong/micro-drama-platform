"""ST22 视频分层合成。只读实拍，使用同机位首尾帧中暴露的背景。"""
import json
from pathlib import Path
import subprocess as sp
import sys
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
L = Path(__file__).resolve().parent
SOURCE = L/'M023R133/original.mp4'
OUT = L/'post'
OUT.mkdir(exist_ok=True)
Y, X = np.mgrid[:720,:1280].astype(np.float32)
def step(low, high, val):
    a = np.clip((val-low)/(high-low),0,1)
    return a*a*(3-2*a)

def blur(x,s):
    return cv.GaussianBlur(x,(0,0),s)

def get_frames():
    cap=cv.VideoCapture(str(SOURCE))
    frames=[]
    while True:
        ok, frame=cap.read()
        if not ok:break
        frames.append(frame)
    cap.release()
    assert len(frames)==97
    return frames

def compose(frames, first, last, scale=.555, pivot=(567,539)):
    # 画左用收尾时的清景，画右用开头无人遮挡的区域。
    seam=step(-12,12,X-np.clip(439+(Y-373)*.36,439,498))[:,:,None]
    back = frames[-1].astype(np.float32)*(1-seam)+frames[0]*seam
    clean = np.uint8(np.round(back))
    clean0 = blur(clean,1.0)
    # 同机位留住原始柱影、自然水纹和雕像，不让人物清除区越过石像边缘。
    coverage = (step(226,259,X)*step(688,665,X)*step(16,48,Y))
    cover=coverage[:,:,None]
    # 刚体坐标变换。以右脚最终支撑点为轴，保持原拍脚部接触时长和相对运动。
    matrix = np.float32([[scale,0,pivot[0]-scale*585],[0,scale,pivot[1]-scale*531]])
    def warp(img):
        return cv.warpAffine(img, matrix, (1280,720),flags=cv.INTER_LINEAR)
    for num in range(first,last):
        frame = frames[num]
        d = cv.absdiff(blur(frame,1.0), clean0).max(axis=2)
        mask = ((d>16)&(X>230)&(X<670)&(Y>38)).astype(np.uint8)
        mask = cv.morphologyEx(mask,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(7,7)))
        _, labels, stats,_ = cv.connectedComponentsWithStats(mask)
        comp = 1+np.argmax(stats[1:,cv.CC_STAT_AREA])
        mask=(labels==comp).astype(np.uint8)
        contour,h = cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
        for n,c in enumerate(contour):
            if h[0,n,3]>=0 and cv.contourArea(c)<430:
                cv.drawContours(mask,[c],0,1,cv.FILLED)
        core=mask.astype(np.float32)
        hard=blur(cv.erode(core,np.ones((3,3),np.uint8)),.72)
        offSource=frame.astype(np.float32)-back
        bgr=frame.astype(np.float32)*(1-cover)+back*cover
        # 湿石上的原始接触阴影和反射。保留下方软暗部而不连带缩放石面纹理。
        floorY = np.interp(num,[10,22,33,42,54,96],[645,638,555,551,534,534])
        refl=step(floorY-12,floorY+5,Y)
        boots=(frame[:,:,2]<74)&(frame[:,:,1]<79)
        hard=hard*(1-refl*(1-blur(boots.astype(np.float32),1.15)))
        soft=blur(cv.dilate(core,np.ones((3,3),np.uint8)),.75)*step(5,28,d.astype(np.float32))
        alpha=np.maximum(hard,soft*(1-refl))
        residual = blur(offSource.mean(axis=2),2.0)
        centre=np.interp(num,[10,22,36,54,96],[375,452,494,577,577])
        weight = step(164,100,np.abs(X-centre))*step(floorY-58,floorY-1,Y)*step(720,680,Y)
        dark=1+np.minimum(residual,0)/np.maximum(blur(back.mean(axis=2),2),55)
        absorb=np.clip(1-(1-dark)*weight,.35,1)
        bgr *= (1-warp(1-absorb))[:,:,None]
        rgb = frame.astype(np.float32)
        # 先预乘透明度再缩小，减少细带与刀柄边缘的底色。
        alphaA=warp(blur(alpha,.68))[:,:,None]
        fg=warp(blur(rgb*alpha[:,:,None],.68))
        result=fg+bgr*(1-alphaA)
        yield np.uint8(np.rint(np.clip(result,0,255))),np.uint8(np.round(255*alpha))

def encode(name, first=11,last=97):
    dest=OUT/(name+'.mkv')
    assert not dest.exists()
    frames=get_frames()
    pipe=sp.Popen(['ffmpeg','-v','error','-n','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-c:v','ffv1','-level','3','-threads','5','-pix_fmt','bgr0',str(dest)],stdin=sp.PIPE)
    matte=sp.Popen(['ffmpeg','-v','error','-n','-nostdin','-f','rawvideo','-pix_fmt','gray','-s','1280x720','-r','24','-i','-','-an','-c:v','ffv1','-threads','3',str(OUT/(name+'-matte.mkv'))],stdin=sp.PIPE)
    try:
        for pic,mask in compose(frames,first,last):
            pipe.stdin.write(pic.tobytes())
            matte.stdin.write(mask.tobytes())
    finally:
        pipe.stdin.close();matte.stdin.close()
    assert pipe.wait()==0 and matte.wait()==0
    print(name,first,last,last-first)

if __name__=='__main__':
    encode(sys.argv[1])
