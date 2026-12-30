from cut import *
import cv2, numpy as np
B=W/'review'
B.mkdir(exist_ok=True)
def audio(p):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','hash','-']).decode().strip()
def meta(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate,codec_type,nb_frames,start_time,duration:format=duration','-of','json',str(p)]))
old=O/OUT.name
assert audio(OUT)==audio(old)
assert meta(OUT)==meta(old),(meta(OUT),meta(old))
assert sha(W/'captions.ass')==sha(O/'captions.s1.zh.ass')
layers=read(W/'layers.json')
capture=cv2.VideoCapture(str(OUT))
i=0
groups=[]
motion=[]
phones=[]
while True:
    success,frame=capture.read()
    if not success:break
    layer=next(s for s in layers if s['start']<=i<s['end'])
    k=layer['shot']
    norm=frame.copy()
    if k=='V02':
        motion.append(cv2.resize(frame[426:1034],(360,202),interpolation=cv2.INTER_AREA))
        norm[426:1034]=0
    if i==layer['start']: diff=999
    else:
        delta=cv2.absdiff(norm,ref)
        diff=float(cv2.resize(delta,(135,240),interpolation=cv2.INTER_AREA).max())
    if diff>22:
        ref=norm
        name=f'{i:03}.png'
        groups.append(dict(shot=k,start=i,frame=name,max_delta=0))
        cv2.imwrite(str(B/name),frame)
        phones.append(cv2.resize(frame,(360,640),interpolation=cv2.INTER_AREA))
    groups[-1].update(end=i+1,max_delta=max(groups[-1]['max_delta'],0 if diff>22 else diff))
    i+=1
assert i==816 and len(motion)==144
for items,rows,cols,key in [(motion,6,4,'flight'),(phones,2,4,'screen')]:
    size=rows*cols
    for n in range(0,len(items),size):
        page=items[n:n+size]
        page.extend([np.zeros_like(items[0])]*(size-len(page)))
        cv2.imwrite(str(B/f'{key}{n//size}.png'),np.vstack([np.hstack(page[j:j+cols]) for j in range(0,size,cols)]))
save(B/'coverage.json',dict(video=sha(OUT),metadata=meta(OUT),audio_packets=audio(OUT),original=sha(old),frames=i,method='按镜头、动画阶段和实际解码帧的变化分组。每帧与组首帧按8×8像素平均绝对色差比对，任一通道任一块超过22即另列原帧。V02的动态区域单列全部144帧，flight0至5按从左向右、从上到下排列。区间左闭右开。压缩差异和缩略图可能漏掉极微小文字。',groups=groups))
print(i,len(groups),sha(OUT),audio(OUT))

