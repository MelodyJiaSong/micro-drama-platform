"""Decode through the last frame; flag black, extreme highlights, long holds and abrupt full-field changes for human review."""
from catalog import home, c, sha, rel, doc
import numpy as np, subprocess,sys,json
from pathlib import Path
def measure(p):
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,nb_frames,r_frame_rate,duration,width,height','-of','json',str(p)]))['streams']
    assert len(streams)==1 and streams[0]['codec_type']=='video',p
    info=streams[0]
    fps,den=map(int,info['r_frame_rate'].split('/'));fps/=den
    raw=subprocess.check_output(['ffmpeg','-nostdin','-threads','2','-v','error','-xerror','-i',str(p),'-an','-vf','scale=160:90:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
    frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,160*90)
    assert len(frames)==int(info['nb_frames'])
    values=frames.mean(1)
    dif=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(1)
    changes=np.where(dif>.15)[0]+1
    streak=np.diff(np.r_[0,changes,len(frames)])
    hold=max(streak);where=int(streak.argmax())
    return [rel(c,p),sha(p),info['codec_name'],f"{info['width']}×{info['height']}",len(frames),f'{fps:.3f}',info['duration'],int((values<7).sum()),round(values[0],2),round(values[-1],2),round(values.max(),2),round((frames>=251).mean(1).max()*100,2),int(hold),int(np.r_[0,changes][where]),round(dif.max(),2),int(dif.argmax()+1)]
def inspect(paths,title):
    rows=[]
    for p in paths:
        v=measure(p)
        print(p.name,v[4:8],v[11:],flush=True);rows.append(v)
    out=home/(title+'.tsv')
    out.write_text('\n'.join(['\t'.join(map(str,a)) for a in [['角色相对路径','sha256','编码','分辨率','帧数','fps','秒','黑帧','首亮度','尾亮度','最大亮度','峰值白区%','最长低变化帧数','低变化始帧','最大均差','最大均差帧']]+rows])+'\n','utf8')
if __name__=='__main__':
    inspect(sorted((c/'skills').glob(sys.argv[1] if len(sys.argv)>1 else 'k*/ref/*/*.mp4')),sys.argv[2] if len(sys.argv)>2 else '原作解码检查')
