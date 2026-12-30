"""基于原回片的颈部跟踪。脸部按一个刚体旋转，领口以下锁回原始表演。"""
from composite import *
import math

# 逐帧跟踪领口和耳下的连接点。只有收步后的仰视量需要修正。
TRACK=np.float32([
    [33,499,141], [36,512,143], [39,530,145], [42,548,141],
    [45,565,138], [48,574,137], [51,580,136], [54,583,137],
    [57,583,137],[60,581,136],[63,579,134],[66,577,133],
    [69,577,133],[72,577,132],[75,577,133],[78,578,132],
    [81,579,133],[84,580,133],[87,581,133],[90,583,134],
    [93,585,135],[96,585,135]
])

def anchor(num):
    return tuple(float(np.interp(num,TRACK[:,0],axis)) for axis in TRACK.T[1:])

def weight(num,tilt):
    return tilt*(step(37,64,num)*.76+step(52,71,num)*.24)-1.7*step(85,96,num)

def process(name, tilt):
    units=[cv.VideoCapture(str(path)) for path in [SOURCE,OUT/'scale1.mkv',OUT/'scale1-matte.mkv']]
    for cap in units: assert cap.isOpened()
    frames=get_frames()
    seam=step(-12,12,X-np.clip(439+(Y-373)*.36,439,498))[:,:,None]
    back=np.uint8(np.rint(frames[-1].astype(np.float32)*(1-seam)+frames[0]*seam))
    # 同一实拍镜头不二次缩放，局部按原尺寸采样后合成。额外采样用于布带和发丝抗锯齿。
    k=.555
    y0,y1,x0,x1=242,383,432,660
    factor=3
    yy,xx=np.mgrid[y0*factor:y1*factor,x0*factor:x1*factor].astype(np.float32)
    yy=((yy-1)/factor-539)/k+531
    xx=((xx-1)/factor-567)/k+585
    box=(x1-x0,y1-y0)
    primary=back[y0:y1,x0:x1].astype(np.float32)
    feather=step(361,345,Y[y0:y1,x0:x1])[:,:,None]
    out=OUT/(name+'.mkv')
    assert not out.exists()
    cmd=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-c:v','ffv1','-level','3','-threads','6','-pix_fmt','bgr0',str(out)]
    change=[]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for num in range(11,97):
            ok,base=units[1].read()
            ok2,matte=units[2].read()
            assert ok and ok2
            angle=weight(num,tilt)
            if angle>.03:
                px,py=anchor(num)
                dx,dy=xx-px,yy-py
                phi=np.degrees(np.arctan2(dx,-dy))
                # 头部的视线由转身时肩颈连带，宽度渐变带仅放在衣领和束发带过渡处。
                mix=step(-149,-82,phi)*step(127,57,phi)
                theta=np.float32(math.radians(angle))*mix.astype('float32')
                cos,sin=np.cos(theta),np.sin(theta)
                mapx=px+dx*cos-dy*sin
                mapy=py+dy*cos+dx*sin
                # 保持发尾重力方向，转头过程中对发根后的软带单独放松。
                src=frames[num]
                fg=cv.remap(src,mapx,mapy,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT).astype(np.float32)
                a=cv.remap(matte[:,:,0],mapx,mapy,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT).astype(np.float32) / 255
                a3=a[:,:,None]
                layer=cv.resize(fg*a3,box,interpolation=cv.INTER_AREA)
                color=primary*(1-cv.resize(a,box,interpolation=cv.INTER_AREA)[:,:,None])+layer
                region=base[y0:y1,x0:x1]
                region[:]=np.uint8(np.clip(np.rint(color*feather+region*(1-feather)),0,255))
                change.append([num,round(float(angle),2),round(px,2),round(py,2)])
            proc.stdin.write(base.tobytes())
    finally:
        proc.stdin.close()
        for obj in units:obj.release()
    assert proc.wait()==0
    (OUT/(name+'.json')).write_text(json.dumps(change,ensure_ascii=False,indent=1),'utf8')
    print('view',name,len(change))
if __name__=='__main__':
    process(sys.argv[1],float(sys.argv[2]))
