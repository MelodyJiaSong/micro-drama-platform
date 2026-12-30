from inventory import *
from urllib.parse import quote
import urllib.request as request
import os
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
m=p/'ep03_lotus_take139'
new=read(m/'preview.json')
assert sha(new['video'])==read(u/'verified.json')['sha256']
pairs=[
 (688,loc(14)-8,152,'褐叶靠岸','蹲下试叶，后脚离开台边，失衡'),
 (1108,loc(22),207,'第一尊','先见石像，再仰视、取锤发力'),
 (1419,loc(28),65,'第二尊','收紧到石堤和人物，减少周围柱子入画'),
 (1543,loc(30),63,'第三尊','保留起势，击中时看锤头和石甲'),
 (1658,loc(34)-16,195,'白石像前','先见座铭，再抬眼辨认，放下锤子'),
 (2056,loc(40)-24,78,'第四尊','省去重复正面全景，在近处看石像崩开'),
 (2266,loc(44)-4,83,'换叶','先跟脚步，到褐叶时右手仍握锤'),
 (2433,loc(48)-12,156,'第五尊','借用第四尊的落石局部，再看锤柄裂纹'),
 (2848,loc(55)-2,174,'最后一击','锤断，石像落入雾湖，想起「回头是岸」再抬眼'),
 (3073,loc(59),122,'阵心','回到先前来过的石台，踏上方砖，白光变成金色'),
 (3382,loc(64),275,'跑过石桥','踏稳就跑，进桃林先读石头上的字，闻声再看桥')]
assert all(a+n<=3795 and 0<=b<=total-n for a,b,n,*_ in pairs)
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
title+=line('After',1440,35,'139    ·    本次试剪',0,count)
for j,(a,b,n,c,caption)in enumerate(pairs,1):
 title+=line('Caption',960,644,f'{j:02d}   /   {len(pairs):02d}      {c}    ·    {caption}',counter,counter+n)
 counter+=n
assert counter==count
(f/'legend.ass').write_text(title,encoding='utf-8-sig')
target=f/'pair139.mp4'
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
