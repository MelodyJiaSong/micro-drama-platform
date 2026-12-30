from pathlib import Path
import json,hashlib,subprocess as sp
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];p=d/'previews';b=p/'ep03_spring_ly45/_internal';i=w.parent
def read(f):return json.loads(f.read_bytes())
def save(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
def ff(*args):return sp.check_output(['ffmpeg','-v','error','-nostdin','-y',*map(str,args)])
q=p/'ep03_s8_board108';q.mkdir(exist_ok=True)
art=d.parents[1]/'2_世界观人设'
f=list(map(Path,read(w/'files.json')))
fruit=art/'props/p21_随身鲜果/p21_随身鲜果.png'
gate=art/'background/xianling/palace_v3/stonepair/views/island/garden4.png'
spec=[
(f[16],50,'仙灵洞天','桥头刻石。李逍遥低声念出四个字。','仙灵洞天？',''),
(fruit,18,'收下一枚果子','一枚带露的果子落在行囊的麻布上。','',''),
(f[1],33,'采止血草','他俯身采草，目光扫向前方。','',''),
(gate,38,'双像桥口','穿出桃林，前方的桥口立着两尊石像。','',''),
(f[2],34,'被挡回来','刚要上桥，一股力量把他推回岸上。','','crop=iw*0.65:ih*0.65:0:ih*0.055,'),
(f[3],43,'林后水响','他站稳，忽听树后传来水声，侧头去寻。','',''),
(f[5],44,'一件蓝衫','顺着视线，湖边树桩上搭着一件靛蓝外衫。','',''),
(f[6],26,'白花簪','白花簪压在蓝衫上，水声还在继续。','',''),
(f[7],21,'水面漾开','花瓣随涟漪荡开。','',''),
(f[8],53,'木瓢倾水','一瓢清水从画外倾下。切在水流上，留到下一场才看见赵灵儿。','','')]
N=sum(x[1] for x in spec);length=N/24
items=[];filters=[];args=[];t=0
for j,(src,n,name,detail,sub,crop) in enumerate(spec,1):
 path=w/f'st{j:02}.jpg'
 ff('-i',src,'-vf',crop+'scale=1280:720:force_original_aspect_ratio=increase:flags=lanczos,crop=1280:720,setsar=1','-q:v',1,'-frames:v',1,path)
 args+=['-i',path]
 filters.append(f'[{j-1}:v]format=yuv420p,setsar=1,loop=loop={n-1}:size=1:start=0,settb=1/24,setpts=N[v{j}]')
 items.append(dict(chapter='s8',shot=f'st{j}',key=f's8_st{j}',title=name,detail=detail,note=detail,t=t/24,end=(t+n)/24,image=path.as_posix(),subtitle=sub,badge=f'故事板 · {n/24:.2f} 秒',referenceUse='preview-only'))
 t+=n
audio=p/'s38_review_v1/_internal/scene.wav'
spring=Path(read(p/'ep03_spring_ly45/preview.json')['video'])
args+=['-i',audio,'-i',spring]
filters+=[''.join(f'[v{j}]' for j in range(1,11))+f'concat=n=10:v=1:a=0,settb=1/24,setpts=N,fps=24,fade=t=out:st={length-.36}:d=0.36[vout]', '[10:a]atrim=start=6.97:end=15.77,asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.14[a]',f'[11:a]atrim=start={28.85-length+7.9}:end=28.85,asetpts=PTS-STARTPTS,aresample=48000,volume=0.65[b]',f'[a][b]acrossfade=d=0.9:c1=qsin:c2=qsin,afade=t=out:st={length-.68}:d=0.68,alimiter=limit=0.91:latency=1[aout]']
vid=q/'peach.mp4'
ff(*args,'-filter_complex',';'.join(filters),'-map','[vout]','-map','[aout]','-r',24,'-c:v','libx264','-threads',6,'-preset','veryfast','-crf',15,'-c:a','aac','-b:a','224k','-movflags','+faststart',vid)
h=sha(vid)
z=dict(version=3,title='仙剑奇侠传 · EP03 · S8 桃林水声',part='ep03',lang='zh',tagline='有声故事板 · 从刻石到一瓢水 · 真人风格静帧剪辑',items=items,chapters=[dict(id='s8',title='桃林水声',t=0)],video=vid.as_posix(),duration=length,sha256=h,editVersion=h[:12],referenceUse='preview-only')
save(q/'preview.json',z);save(w/'sources.json',dict(originals=[dict(path=x[0].as_posix(),frames=x[1],sha=sha(x[0]))for x in spec],audio=[audio.as_posix(),spring.as_posix()],sha=h))
print(length,h[:12])
ff('-i',vid,'-vf',"select='"+'+'.join(f"eq(n,{round(x['t']*24)+4})" for x in items)+"',scale=228:-2,tile=5x2",'-frames:v',1,w/'review.jpg')
