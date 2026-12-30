"""Play through the local silent work prints in wall-clock time and sample the decoded stream. Never request a music stream."""
from release import *
import time,concurrent.futures,sys
def play(p,real=True,frames=None):
    start=dt.datetime.now(dt.timezone.utc)
    q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,width,height,r_frame_rate,duration,nb_frames','-of','json',str(p)]))['streams']
    if len(q)!=1 or q[0]['codec_type']!='video':raise ValueError(p)
    q=q[0];n=int(q['nb_frames']); W,H=q['width'],q['height'];w=800 if 'Sync' in p.name else 512
    h=round(H*w/W)
    rate,divider=map(int,q['r_frame_rate'].split('/'));dtf=rate/divider
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','1']+(['-re'] if real else [])+['-i',str(p),'-an','-vf',f'scale={w}:{h}:flags=area','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']
    frames=frames or [0,n//3,n//2,2*n//3,n-1]
    frames=sorted(set([0,n-1]+frames))
    rows=[]; times=[]; first=time.monotonic()
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        k=0
        while True:
            b=proc.stdout.read(w*h*3)
            if not b:break
            if len(b)!=w*h*3:raise ValueError(p)
            if k in frames:
                times.append((k,round(time.monotonic()-first,3)))
                rows.append(Image.frombytes('RGB',(w,h),b))
            k+=1
        assert proc.wait()==0 and k==n,(p,k,n)
    elapsed=time.monotonic()-first
    cols=2 if w>=640 else 3
    canvas=Image.new('RGB',(cols*w,((len(rows)+cols-1)//cols)*(h+19)),(16,21,27))
    label=ImageDraw.Draw(canvas)
    for j,im in enumerate(rows):
        x=j%cols*w;y=j//cols*(h+19)
        canvas.paste(im,(x,y));label.text((x+7,y+h+2),f'{p.stem}    F{frames[j]} / {n-1}     {frames[j]/dtf:.3f} s',fill='#f7d9a2')
    suffix=p.parent.name+'_'+p.stem
    canvas.save(home/'_cache'/(suffix+'.jpg'),quality=92)
    return rel(c,p),sha(p),'原速时钟' if real else '解码',start.isoformat(),k,dtf,q['duration'],round(elapsed,3),','.join(str(a)+'@'+str(b) for a,b in times)
def check(paths,output,choices=None,n=3,real=True):
    rows=[['相对人物','sha256','模式','UTC','完整帧数','fps','文件秒','解码用时','采样F@墙钟秒']]
    def get(p):return play(p,real,(choices or {}).get(p.name))
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as pool:
        for row in pool.map(get,paths):
            print(row[0],row[3:8],flush=True);rows.append(row)
    table(output,rows)
def view(n,rev,pr=project):
    out=bundle(n,rev);s=readonly_score(n,pr)
    choices={p.name:[i*(4 if '4x' in p.name else 1) for i in s['beats']] for p in out.glob('*.mp4')}
    return check(sorted(out.glob('*.mp4')),home/f'k{n}_{rev}_原速播放.tsv',choices)
if __name__=='__main__':
    for item in sys.argv[2].split(','):view(int(item),sys.argv[1])
