"""选择已复看的底片。字幕单独渲染，旧版与各次返修不覆盖。"""
from edition import *
from PIL import Image
os.chdir(V)
tl=get(V/'timeline.json');F=sum(r['frames'] for r in tl);T=F/24
def identify(x):
 n=x['sid'];p=snap(x);v=1
 if n in picks:
  v=picks[n];p=V/'revise'/n/f'r{v}.png'
 bridge={'c34':'c34b'}.get(n,n)
 if bridge in ('c11a','c32','c33','c34b','b28','e11a','e11b','e14a','e16a','e16b'):
  v=4;p=V/'bridges'/bridge/'take.png'
 with Image.open(p)as im:sz=im.size;im.verify()
 assert sz[0]>=1500 and abs(sz[0]/sz[1]-16/9)<.003,(n,sz)
 return dict(sid=n,n=x['n'],key=x['key'],title=x['title'],source=rel(p),baseline=rel(snap(x)) if snap(x).exists()else None,take=v,size=sz,sha256=sha(p),frame=x['frame'],length=x['frames'])
reviewed='a26 a39 b16 b17 c01 c41 e17 e19 a27 b06 b07 b08 b11 b13 b14 b19 c04 c11 c15 c18 c21 c22 c23 c29 c34 c40 d02 d06 d13 d17 d19 d24 d30 d31 d33 d35 d36 d37 e11 e14 e16 e29 f14 f18'
picks={t:2 for t in reviewed.split()}
picks.update(e13=3,d37=3,e31=3)
def choose(save='selection'):
 data=[identify(r)for r in tl]
 assert len({row['sha256'] for row in data})==len(data)
 dump(V/(save+'.json'),data)
 print(len(data),'distinct, reused original',sum(1 for x in data if '/v2/' in x['source']),'retakes',sum(1 for x in data if x['take']>1))
 return data
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',p]))
def video(target,seq,kind='board',width=1920):
 height=width*9//16;file=V/(target+'.ffconcat')
 txt=['ffconcat version 1.0']
 for row in seq+[seq[-1]]:
  p=R/row['source']
  txt.extend(["file '"+p.as_posix()+"'","option framerate 24",f"duration {row['length']/24:.8f}"])
 write(file,'\n'.join(txt)+'\n')
 count=sum(x['length']for x in seq);clip=V/(target+'.mp4')
 filt=f'scale={width}:{height}:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,fps=24,ass=dialogue.ass,fade=t=in:s=0:n=12,fade=t=out:s={count-24}:n=24'
 cmd=['-f','concat','-safe','0','-i',str(file),'-vf',filt]
 finish(clip,cmd,count,audiofile="mix.m4a" if target!="open" else "sample.m4a")
def finish(clip,cmd,count,audiofile='mix.m4a',speed='veryfast',q=16):
 f=Path(clip);f.parent.mkdir(exist_ok=True,parents=True)
 dst=f.with_name('making-'+f.name)
 args=['ffmpeg','-y','-loglevel','error','-nostdin','-filter_threads','6']
 opts=cmd[cmd.index('-vf'):] if '-vf'in cmd else[]
 args+=cmd[:len(cmd)-len(opts)]+['-i',str(audiofile)]+opts+['-map','0:v:0','-map','1:a:0','-t',str(count/24),'-c:v','libx264','-threads','12','-pix_fmt','yuv420p','-preset',speed,'-crf',str(q),'-g','48','-bf','3','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','copy','-movflags','+faststart',str(dst)]
 sp.run(args,check=True)
 u=probe(dst);v=next(x for x in u['streams']if x['codec_type']=='video');a=next(x for x in u['streams']if x['codec_type']=='audio')
 print(dst.name,v['nb_frames'],v['width'],v['height'],v['avg_frame_rate'],v['duration'],a['duration'],flush=True)
 assert int(v['nb_frames'])==count and abs(float(a['duration'])-count/24)<.05
 os.replace(dst,f)
if __name__=='__main__':
 if 'sample'in sys.argv:video('open',choose('workprint')[:16])
 if 'make'in sys.argv:video('screening',choose())
