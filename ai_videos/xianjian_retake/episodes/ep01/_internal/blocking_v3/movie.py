from shared import *
data=read(work/'frames.json')
frames=[f for fs in data.values() for f in fs]
assert all(a['t']<b['t'] for a,b in zip(frames,frames[1:]))
def ffline(f):
    return "file '"+(root/f['image']).as_posix()+"'\noption framerate 30\n"
script="ffconcat version 1.0\n";cuts=[]
for f,nextf in zip(frames,frames[1:]+[{'t':10061/30}]):
    start=round(f['t']*30);end=round(nextf['t']*30)
    assert end>start
    cuts.append(dict(start=start,end=end,image=f['image'],sha256=sha(root/f['image'])))
    script+=ffline(f)+"duration %.9f\n"%((end-start)/30)
(work/'timeline.ffconcat').write_text(script+ffline(frames[-1]),encoding='utf8')
save(work/'cuts.json',cuts)
srt=rel(BASE/'_internal/zh.srt')
cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',work/'timeline.ffconcat','-i',BASE/'_internal/mix.wav','-filter_threads','3','-vf',"fps=30,subtitles="+srt+":force_style='FontName=Microsoft YaHei,FontSize=16,Outline=1.3,Shadow=0,MarginV=17'",'-t','335.366667','-c:v','libx264','-threads','6','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart',work/'review.mp4']
run(cmd)
(work/'review.mp4').replace(dest/'ep01_blocking_v3.mp4')
print('video ready',len(cuts),flush=True)
