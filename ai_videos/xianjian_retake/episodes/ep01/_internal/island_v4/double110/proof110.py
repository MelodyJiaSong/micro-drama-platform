from common110 import *
from PIL import Image
import numpy as np,soundfile as sf
pal=R/'Pal98/_capture';sys.path.insert(0,str(pal))
from frames import Frames
sys.path.insert(0,str(I/'guard109'));from audio109 import stock,put,fade,rms,gain,SR,ix,samples
os.chdir(R)
L=I/'lotus110'
dest=E/'previews/ep03_lotus_game110'
folder=dest/'_internal'
folder.mkdir(exist_ok=True,parents=True)
recordings={}
for label in ('clear','test','five','six'):
 recordings[label]=Frames(L/label)
def rows(tag):return {t['j']:t for t in read(L/(tag+'.json'))}
def hits(tag):
 return [v.a for v in recordings[tag].logs if v.k=='touch' and 238<=v.a<=243 and v.t>=974500]
plate=[1024,912]
assert hits('six')==hits('clear')==[242,241,243,239,238,240] and hits('five')==hits('six')[:5]
a=rows('six');b=rows('five')
assert a[698]['after']==b[732]['after']==a[742]['after']==plate
assert a[698]['objects']['263'][3]==b[732]['objects']['263'][3]==0
assert a[239]['objects']['263'][3]==a[741]['objects']['263'][3]==1
assert b[732]['sc']==a[741]['sc']==18 and a[742]['sc']==19
assert not a[239]['hammer'] and b[732]['hammer']
assert '空的莲蓬' in rows('test')[712]['dialogue']
for tag in ('clear','test','five','six'):
 assert sum(e.t>=974500 and e.k=='sfx'and e.a==262 for e in recordings[tag].logs)==len(hits(tag))
 assert sum(e.t>=974500 and e.k=='sfx'and e.a==260 for e in recordings[tag].logs)==int(tag in ('clear','six'))
assert a[199]['events'][:3]==[['touch',244,4055,0],['touch',245,4062,0],['touch',250,4101,0]]
parts=[]
def add(run,t,end,c,name,note):parts.append((run,t,end,c,name,note))
add('six',974500,978900,1,'第一次踩砖','从绿叶走上八角台，站在灰色方砖上。水面没有变化。')
add('test',977580,981000,1,'同一片褐叶能送人回来','走上它，过水停住。换脚再上同一片叶子，又回到刚才的石台。')
add('clear',979400,992100,1,'换叶，绕过柱列','脚在叶心不再迈步，褐叶自己转弯。遇到柱列时，换另一片叶子。')
add('clear',992100,998890,2,'第一尊 · 人与像','沿短堤到台上。看两者脚底和头顶，石武士高出人一截。')
add('test',1027880,1029840,2,'第一次摘莲子','李逍遥从莲蓬里取走一颗雪莲子。')
add('test',1041260,1043190,2,'第二次摸到空莲蓬','故意换错叶子绕回原处。莲子已被摘走，不能重拿。')
for j,title,desc in [(216,'第二尊','从柱列转到石台，挥锤。'),(220,'第三尊','身后的路还没有打开。'),(224,'观音与刻字','苦海无涯，回头是岸。白衣观音不能算作待破的武士。'),(227,'第四尊','穿过水路登上大平台。'),(232,'第五尊','同一平台上还有另一尊。'),(236,'五张灵符','折入柱后的支路，拿到宝箱中的五张符。'),(239,'第六尊与断锤','第六具石像应声而碎，破天锤也断了。')]:
 t=rows('clear')[j]
 add('clear',t['start']-1300 if j not in (224,236) else t['end']-(4170 if j==224 else 5020),t['end'],2,title,desc)
add('five',1269940,1274636,3,'对照一 · 五尊就踩','这一遍刻意留下最后一尊。走到中央同一块砖，停了两秒，石路没有出现。')
add('six',1274358,1277958,3,'对照二 · 六尊先等','敲完六尊，回到方砖附近先停步等待。水上仍没有路。')
add('six',1277958,1280610,3,'踩砖升桥','从褐叶走到正中，水花涌出，一排石柱升起。机关音效编号 260。')
add('clear',1277020,1281310,3,'再走一遍','另一遍直接回台。升桥时刻同样紧接踏上砖心。')
counts=[round((end-t)/40) for _,t,end,*_ in parts]
n=sum(counts);clock=0;ch=[];items=[];steps=[]
audio=np.zeros((n*1920,2),'f')
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','320x200','-r','25','-i','-','-vf','scale=1152:720:flags=neighbor,pad=1280:720:64:0:black','-an','-c:v','libx264','-crf','14','-preset','veryfast','-threads','4','-pix_fmt','yuv420p',str(L/'game.mp4')]
proc=sp.Popen(cmd,stdin=sp.PIPE)
for index,((tag,start,stop,s,name,note),count) in enumerate(zip(parts,counts)):
 f=recordings[tag];sec=clock/25
 c='s'+str(s)
 if not ch or ch[-1]['id']!=c:ch.append(dict(id=c,title=['','绿叶和褐叶','六尊石像与岔路','同一块砖的对照'][s],t=sec))
 events=[(int(e.t),e.k,int(e.a)) for e in f.logs if start<=e.t<stop and e.k in ['sfx','touch','msg','use']]
 for t,k,v in events:
  if k=='sfx':put(audio,stock(v),sec+(t-start)*.001,-24)
 path=folder/(f'shot{index+1}.png')
 for m in range(count):
  image=f.still(f.at(start+40*m))
  if m==int(count*(.76 if s==3 else .43)):image.save(path)
  proc.stdin.write(image.tobytes())
 clock+=count
 items.append(dict(t=sec,end=clock/25,chapter=c,shot='st'+str(1+sum(x['chapter']==c for x in items)),title=name,note=note,detail=note,image=rel(path),badge='98 柔情版 · 原速'))
 steps.append(dict(run=tag,start=start,stop=stop,events=events))
proc.stdin.close();assert not proc.wait()
for v in recordings.values():v.close()
track=D/'_internal/music/original/077.wav';assert sha(track)==next(z['sha']for z in read(I/'rim/score.json')['score']if z['n']==77)
song=samples(track);put(audio,song,0,-28.6,.35,1)
sf.write(L/'game.wav',fade(audio,.09,.17),SR,subtype='FLOAT')
sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',L/'game.mp4','-i',L/'game.wav','-c:v','copy','-af','alimiter=limit=0.78:level=false:latency=1','-c:a','aac','-b:a','192k','-movflags','+faststart',L/'evidence.mp4'],check=True)
h=sha(L/'evidence.mp4');mp=dest/f'walk_{h[:12]}.mp4';shutil.copyfile(L/'evidence.mp4',mp)
save(folder/'evidence.json',dict(parts=steps,runs={k:dict(steps=read(L/(k+'.json')),events=sha(L/k/'events.tsv'))for k in recordings},tested='0/5/6, 6+wait vs 6+step',music=sha(track),video=h))
save(dest/'preview.json',dict(version=3,title='荷叶迷宫 · 同一块砖踩了三次',part='ep03',lang='zh',tagline='98 柔情版 · 四次实机节选 · 原速',duration=clock/25,video=rel(mp),sha256=h,editVersion=h[:12],items=items,chapters=ch,navigation=[dict(label='回到有声故事板',href='/episode-preview?path='+rel(E/'previews/ep03_lotus110')+'&audio=1')],notes=[dict(title='怎么核对',items=['第三段连看五尊、六尊停步、六尊踩砖，再看第二遍升桥。场景图像直接来自四次实机记录，音乐沿用本地游戏曲目 077，音效依触发时间复位。','实机是灰蓝砖和白柱升桥。砖缝亮起、叶面花瓣与角色反应属于改编。'])]))
print(clock/25,ch,h[:12],len(steps))
