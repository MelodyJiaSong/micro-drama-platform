from inventory import *
from urllib.parse import quote
import urllib.request as request
import os
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
m=p/'ep03_lotus_take135'
new=read(m/'preview.json')
assert sha(new['video'])==read(u/'verified.json')['sha256']
pairs=[
 (688,646,96,'铜叶靠岸','俯身看叶，再用靴尖试探'),
 (1172,998,164,'第一尊','看清对手、取锤、击中石甲'),
 (1698,1415,246,'白石像前','停锤，看到座下刻字，再认出菩萨'),
 (2197,1790,124,'换叶','踩过两片青叶，落到另一片褐叶'),
 (2398,1894,149,'第五尊','发力后，看向手里的锤子'),
 (2858,2276,94,'最后一击','倒像和水花保留，水面衔接下一镜'),
 (3433,2751,115,'跑过石桥','保留奔跑的速度，接进桃林')]
f=u/'compare';f.mkdir(exist_ok=True)
work=f/'working';work.mkdir(exist_ok=True)
# Sequences are contiguous within each side. No interpolated poses, freezes, or time warping.
def rc(path,ix):
 src=Path(path)
 with (work/(ix+'.yuv')).open('wb')as o:
  for a,b,n,*_ in pairs:
   cut=a if ix=='old'else b
   cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','3','-ss',f'{cut/24:.8f}','-i',str(src),'-map','0:v:0','-frames:v',str(n),'-vf','scale=960:540:flags=lanczos,format=yuv420p','-fps_mode','passthrough','-threads','3','-f','rawvideo','-']
   sp.run(cmd,stdout=o,check=True)
   assert o.tell()%777600==0
rc(film,'old');rc(new['video'],'new')
def stamp(f):
 c=round(f/24*100);return f'0:{c//6000:02d}:{c%6000//100:02d}.{c%100:02d}'
title=r'''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 676
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Before,Microsoft YaHei,30,&H00B9C2D5,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: After,Microsoft YaHei,30,&H00CBE7A5,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Caption,Microsoft YaHei,28,&H00ECEFEB,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
counter=0
def line(role,x,y,txt,a,b):
 return f'Dialogue: 0,{stamp(a)},{stamp(b)},{role},,0,0,0,,{{\\pos({x},{y})}}{txt}\n'
count=sum(x[2]for x in pairs)
title+=line('Before',480,35,'134B    ·    上一版',0,count)
title+=line('After',1440,35,'135    ·    本次试剪',0,count)
for j,(a,b,n,c,caption)in enumerate(pairs,1):
 title+=line('Caption',960,644,f'{j:02d}   /   07      {c}    ·    {caption}',counter,counter+n)
 counter+=n
assert counter==count
(f/'legend.ass').write_text(title,encoding='utf-8-sig')
target=f/'pair135.mp4'
args=[]
for ix in ('old','new'):
 y=work/(ix+'.yuv');assert y.stat().st_size==count*777600
 args+=['-f','rawvideo','-pix_fmt','yuv420p','-s','960x540','-r','24','-i',str(y)]
chain="[0:v][1:v]hstack,pad=1920:676:0:68:color=0x0c161c,drawbox=x=958:y=68:w=4:h=540:color=0x0c161c:t=fill,ass="+(f/'legend.ass').as_posix()+"[v]"
ff(*args,'-filter_complex',chain,'-map','[v]','-an','-c:v','libx264','-crf',15,'-threads',5,'-preset','veryfast','-movflags','+faststart','-colorspace','bt709','-g',24,target)
assert int(probe(target,'-show_entries','stream=nb_frames')['streams'][0]['nb_frames'])==count
dest=m/('compare_'+sha(target)[:12]+'.mp4')
if not dest.exists():os.link(target,dest)
assert sha(dest)==sha(target)
link='http://127.0.0.1:8766/api/media?path='+quote(dest.as_posix(),safe='/')
with request.urlopen(link,timeout=40)as res:assert res.status==200 and hashlib.sha256(res.read()).hexdigest()==sha(target)
use=VisualUsage(Path.cwd(),(m/'preview.json').resolve(),dict(images=[dict(path=dest.as_posix())],seedance=dict(groups=[])))
added=use.register_previews()
write(f/'pair.json',dict(link=link,sha256=sha(target),sources=[cur['sha256'],new['sha256']],times=pairs,comparisonFrames=count,duration=count/24,referenceUse='preview-only',purpose='comparison',files=use.files,added=added))
ff('-ss','13.25','-i',dest,'-frames:v',1,'-vf','scale=1152:-2','-q:v','2','-update',1,f/'sample.jpg')
print('comparison',count/24,link,flush=True)
