"""Restore the plain metal top face using tracked, deterministic video compositing.
No generation, no local AI model. Preserve original native audio bitstream.
"""
import hashlib,json,subprocess
from pathlib import Path
import cv2,numpy as np
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
source=P/'renders/production278/native/v7_09/video.mp4';out=source.parent/'surface_repair';out.mkdir(exist_ok=True)
cap=cv2.VideoCapture(str(source));fps=cap.get(cv2.CAP_PROP_FPS);width=int(cap.get(3));height=int(cap.get(4));ok,first=cap.read();assert ok and(width,height)==(1280,720)
quad=np.float32([[439,399],[837,399],[887,577],[393,577]])
mask=np.zeros((height,width),np.uint8);cv2.fillConvexPoly(mask,quad.astype(np.int32),255);mask=cv2.erode(mask,np.ones((9,9),np.uint8))
previous=cv2.cvtColor(first,cv2.COLOR_BGR2GRAY);points=cv2.goodFeaturesToTrack(previous,maxCorners=250,qualityLevel=.01,minDistance=6,mask=mask);assert len(points)>30
origin=points.copy();matrix=np.eye(3);current=points.copy();records=[]
tw,th=512,256;yy,xx=np.mgrid[0:th,0:tw];rng=np.random.default_rng(278)
grain=rng.normal(0,.7,(th,tw));shade=8*(1-yy/th)+2*np.sin(xx/tw*np.pi)
texture=np.stack([154+shade+grain,137+shade+grain,121+shade+grain],axis=-1)
gloss=np.exp(-((yy-th*.81)/(th*.024))**2)*9
texture=np.clip(texture+gloss[...,None],0,255).astype(np.uint8)
texture_quad=np.float32([[0,0],[tw-1,0],[tw-1,th-1],[0,th-1]])
silent=out/'video_silent.mp4'
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{width}x{height}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
frame=first;index=0;min_points=100000
while True:
    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    if index:
        tracked,status,error=cv2.calcOpticalFlowPyrLK(previous,gray,current,None,winSize=(31,31),maxLevel=4)
        back,back_status,_=cv2.calcOpticalFlowPyrLK(gray,previous,tracked,None,winSize=(31,31),maxLevel=4)
        good=(status.ravel()==1)&(back_status.ravel()==1)&(np.linalg.norm(back-current,axis=2).ravel()<1.5)
        origin=origin[good];current=tracked[good];assert len(current)>=8,(index,len(current))
        affine,inliers=cv2.estimateAffine2D(origin,current,method=cv2.RANSAC,ransacReprojThreshold=1.5);assert affine is not None;matrix=np.vstack([affine,[0,0,1]])
        inlier=inliers.ravel()==1;origin=origin[inlier];current=current[inlier]
    projected=cv2.perspectiveTransform(quad.reshape(-1,1,2),matrix).reshape(4,2);assert cv2.contourArea(projected)>100
    transform=cv2.getPerspectiveTransform(texture_quad,projected.astype(np.float32));patch=cv2.warpPerspective(texture,transform,(width,height))
    alpha=cv2.warpPerspective(np.full((th,tw),255,np.uint8),transform,(width,height));alpha=cv2.GaussianBlur(alpha,(3,3),.55).astype(np.float32)/255
    repaired=np.clip(frame*(1-alpha[...,None])+patch*alpha[...,None],0,255).astype(np.uint8)
    proc.stdin.write(repaired.tobytes())
    if index%12==0:
        cv2.imwrite(str(out/f'frame_{index:04d}.jpg'),repaired,[cv2.IMWRITE_JPEG_QUALITY,95]);records.append({'frame':index,'t':index/fps,'corners':projected.tolist(),'tracked_points':len(current)})
    min_points=min(min_points,len(current));previous=gray
    if len(current)<35:
        region=np.zeros_like(mask);cv2.fillConvexPoly(region,projected.astype(np.int32),255);region=cv2.erode(region,np.ones((7,7),np.uint8))
        renewed=cv2.goodFeaturesToTrack(gray,maxCorners=160,qualityLevel=.01,minDistance=4,mask=region)
        if renewed is not None and len(renewed)>len(current):current=renewed;origin=cv2.perspectiveTransform(current,np.linalg.inv(matrix))
    ok,frame=cap.read();index+=1
    if not ok:break
cap.release();proc.stdin.close();assert proc.wait()==0
video=out/'video.mp4';subprocess.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(source),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(video)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-err_detect','explode','-i',str(video),'-f','null','-'],check=True)
def audio_hash(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-f','md5','-']).decode().strip()
original_audio=audio_hash(source);new_audio=audio_hash(video);assert original_audio==new_audio
report={'operation':'tracked plain metal surface restoration for G1-SA-01; no generated imagery or AI model','source':source.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':video.relative_to(ROOT).as_posix(),'output_sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'frames':index,'fps':fps,'minimum_tracked_points':min_points,'method':'Classical optical flow + constrained affine RANSAC, opaque brushed neutral metal material, feathered edge. Source camera, people, geometry silhouette and native audio preserved.','source_audio_pcm_md5':original_audio,'output_audio_pcm_md5':new_audio,'audio_pcm_identical':True,'qc':'pending independent actual repaired frames','samples':records}
(R/'switch_surface_repair.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({k:report[k]for k in ['frames','minimum_tracked_points','audio_pcm_identical','output']},ensure_ascii=False))
