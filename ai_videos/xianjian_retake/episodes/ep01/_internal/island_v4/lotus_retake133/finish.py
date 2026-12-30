"""按冻结选帧表渲染 ST22 检查版，再无损接回保留的两侧画面、整轨原声。"""
from pathlib import Path
import json
import hashlib
import sys
import subprocess as sp
import cv2 as cv
import numpy as np

cv.setNumThreads(2)
read = lambda f: json.loads(f.read_bytes())
L = Path(__file__).resolve().parent
POST = L/'post'
DECISION = POST/'decision.json'
decision = read(DECISION)
start, stop = decision['slot']
FPS = decision['fps']
film = Path(decision['previous'])
work = Path(decision['workingVideo'])
part = POST/'ST22.mp4'
def sha(f):
    with f.open('rb') as f0:
        return hashlib.file_digest(f0,'sha256').hexdigest()

def ff(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-n',*map(str,args)],check=True)

def packets(f,t='v'):
    rows=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams',t+':0','-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,dts,flags,data_hash','-of','json',str(f)]))['packets']
    return sorted([(int(x['pts']),int(x['dts']),x['data_hash']) for x in rows])

def retime(a,b,p):
    if p<.025:return a
    if p>.975:return b
    # 水面与布景取相邻实拍时刻。运动区用双向位移对齐，避免袖口和手指出现双影。
    mix=cv.addWeighted(a,1-p,b,p,0)
    rect=np.s_[208:664,318:656]
    left=a[rect]; right=b[rect]
    grey=[cv.cvtColor(m,cv.COLOR_BGR2GRAY) for m in (left,right)]
    flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    forward=flow.calc(*grey,None)
    back=flow.calc(*grey[::-1], None)
    y,x=np.mgrid[:left.shape[0],:left.shape[1]].astype(np.float32)
    la=cv.remap(left,x-forward[:,:,0]*p,y-forward[:,:,1]*p,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    rb=cv.remap(right,x-back[:,:,0]*(1-p),y-back[:,:,1]*(1-p),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    mix[rect]=cv.addWeighted(la,1-p,rb,p,0)
    return mix

def segment():
    assert not part.exists()
    assert sha(work)==decision['workingSha256']
    assert sha(Path(decision['source']))==decision['sourceSha256']
    assert len(decision['pick'])==stop-start==56 and FPS==24
    original=cv.VideoCapture(str(work))
    frames=[]
    while True:
        ok,im=original.read()
        if not ok:break
        frames.append(im)
    original.release()
    assert len(frames)==86
    command=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24',
             '-s','1280x720','-r','24','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1',
             '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-c:v','libx264','-preset','medium','-threads','5','-crf','13','-g','24','-bf','3','-profile:v','high','-level:v','3.1','-video_track_timescale','12288',str(part)]
    proc=sp.Popen(command,stdin=sp.PIPE)
    try:
        for t in decision['pick']:
            u=t-decision['workingSourceFirst']
            assert 0<=u<=len(frames)-1
            n=int(u)
            pic=retime(frames[n],frames[min(n+1,len(frames)-1)],u-n)
            proc.stdin.write(pic.tobytes())
    finally:
        proc.stdin.close()
    assert proc.wait()==0
    assert len(packets(part))==56
    print('ST22',sha(part),flush=True)

def splice():
    assert sha(film)==decision['previousSha256']
    original=packets(film)
    assert start==1108 and stop==1164 and len(original)==4170 and decision['retainOriginalSound']
    segments=[('in.mp4',0,start),('ST22.mp4',start,stop),('out.mp4',stop,len(original))]
    spec=['ffconcat version 1.0']
    for name,a,b in segments:
        file=POST/name
        if name!='ST22.mp4' and not file.exists():
            ff('-ss',f'{a/FPS:.10f}','-i',film,'-map','0:v','-frames:v',b-a,'-c:v','copy',file)
        sample=packets(file)
        assert len(sample)==b-a
        if name!='ST22.mp4':
            assert [t[2] for t in sample]==[t[2]for t in original[a:b]]
        spec.extend([f'file {name}',f'duration {(b-a)/FPS:.10f}'])
    pl=POST/'conform.ffconcat'
    pl.write_text('\n'.join(spec)+'\n',encoding='ascii',newline='\n')
    final=POST/'review133.mp4'
    if not final.exists():
        ff('-f','concat','-safe',0,'-i',pl,'-i',film,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',final)
    video=packets(final)
    audio=packets(final,'a')
    assert len(video)==len(original) and all(x[0]==y[0] for x,y in zip(video,original))
    assert video[:start]==original[:start] and video[stop:]==original[stop:]
    encoded=packets(part)
    # FFmpeg concat 给 IDR 补发参数集。分开查原包和不含 SPS/PPS 的图像载荷，
    # 下方再对全部实际解码帧逐帧比对（包含三个 IDR）。
    changed=[i for i,(x,y) in enumerate(zip(encoded,video[start:stop])) if x[2]!=y[2]]
    def payload(src, first, last):
        meta=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pos,pts,size,flags','-of','json',str(src)]))['packets']
        rows=sorted(meta,key=lambda x:int(x['pts']))[first:last]
        out=[]
        with src.open('rb') as stream:
            for n,row in enumerate(rows):
                if n in changed:assert 'K' in row['flags']
                stream.seek(int(row['pos']))
                data=stream.read(int(row['size']))
                units=[]
                while data:
                    size=int.from_bytes(data[:4],'big')
                    assert 0<size<=len(data)-4
                    if (data[4]&31) not in (7,8):units.append(data[4:size+4])
                    data=data[size+4:]
                assert units
                out.append(units)
        return out
    assert payload(part,0,56)==payload(final,start,stop)
    assert all(x[2]!=y[2] for x,y in zip(video[start:stop],original[start:stop]))
    assert audio==packets(film,'a')
    ff('-xerror','-i',final,'-f','null','-')
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height,r_frame_rate,channels,duration,nb_frames,sample_rate,start_time','-of','json',str(final)]))
    assert float(probe['format']['duration'])==173.75
    # 验证两次 H.264 拼接后各解码参考链独立，除替换区间之外所有帧不变。
    def decode(src):
        table=sp.check_output(['ffmpeg','-v','error','-threads','4','-i',str(src),'-map','0:v:0','-f','framemd5','-']).decode('ascii').splitlines()
        return [line.split(',')[-1].strip()for line in table if line and not line.startswith('#')]
    v132=decode(film); v133=decode(final); inserted=decode(part)
    assert len(v132)==len(v133)==4170 and v133==v132[:start]+inserted+v132[stop:]
    report=dict(source=decision['sourceSha256'],decision=sha(DECISION),previous=sha(film),slot=[start,stop],segment=sha(part),output=sha(final),unchangedFrames=len(video)-len(encoded),unchangedAudioPackets=len(audio),decoded=True,exactFrameComparison=True,probe=probe,referenceUse='preview-only',purpose='cut')
    report.update(keyframesWithRepeatedHeaders=changed,sameAccessUnitsExcludingSpsPps=True)
    (POST/'verified.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('OK',report['output'],len(video),len(audio),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='segment':
        segment()
    elif sys.argv[1]=='splice':
        splice()
