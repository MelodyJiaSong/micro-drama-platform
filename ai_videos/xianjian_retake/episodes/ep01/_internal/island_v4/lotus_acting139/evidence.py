from inventory import *
import cv2 as cv,numpy as np,shutil,os
from PIL import Image,ImageDraw
cv.setNumThreads(3)
qc=u/'qc';ep=qc/'ep03_139';runs={k:Path(v)for k,v in read(qc/'runs.json').items()}
def text(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 f.write_text(v,encoding='utf8',newline='\n')
def cp(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if not dst.exists():os.link(src,dst)
for stage,run in runs.items():
 f=run/'materials/lines.md'
 text(f,'# 放映顺序 · 普通话\n\n按旧版原声时间线对齐，非新转写。下列时段指承载该句的镜头。\n\n'+'\n\n'.join(f"{t['key']} · {t['t']:.2f}–{t['end']:.2f} 秒  \n{t['note']}  \n{dialogue[r['prior']]}"for t,r in zip(items,rows) if r['prior'] in dialogue)+'\n')
src=u/'review139.mp4'
assert sha(src)==read(u/'verified.json')['sha256']
cap=cv.VideoCapture(str(src));assert cap.isOpened()
m=runs['cut']/'materials'; other=runs['episode']/'materials'
still=u/'stills';still.mkdir(exist_ok=True)
data={};targets=set();marks={};times={};byScene=defaultdict(list)
for r,t in zip(rows,items):
 a,b=r['timeline'];times[r['index']]=sorted(set([*range(a,b,6),b-1]))
 targets.update(times[r['index']]);byScene[t['chapter']].append((r,t))
 pos=a+round((b-a-1)*{10:.62,15:.8,19:.75,22:.7,24:.78,25:.39,26:.65,28:.57,30:.86,31:.42,32:.75,34:.21,35:.82,36:.6,40:.3,47:.72,48:.78,56:.37,59:.5,60:.45,61:.74,63:.78,64:.68,65:.6,70:.31}.get(r['prior'],.48))
 marks[pos]=r['index']
for k in range(total):
 assert cap.grab()
 if k in targets or k in marks:
  ok,im=cap.retrieve();assert ok
  if k in marks:assert cv.imwrite(str(still/f'still{marks[k]:03}.jpg'),im,[cv.IMWRITE_JPEG_QUALITY,93])
  if k in targets:data[k]=cv.resize(im,(384,216),interpolation=cv.INTER_AREA)
assert not cap.grab() and len(marks)==len(rows)
cap.release()
def card(file,cells,cols=4,w=336):
 h=w*9//16;rows=(len(cells)+cols-1)//cols
 panel=np.full((rows*(h+21),cols*w,3),22,dtype='uint8')
 for j,(k,name) in enumerate(cells):
  x,y=(j%cols)*w,j//cols*(h+21)
  panel[y+21:y+h+21,x:x+w]=cv.resize(data[k],(w,h),interpolation=cv.INTER_AREA)
  cv.putText(panel,f'{name}  {k}  {display(k)}',(x+5,y+15),cv.FONT_HERSHEY_SIMPLEX,.435,(160,220,239),1,cv.LINE_AA)
 file.parent.mkdir(parents=True,exist_ok=True)
 assert cv.imwrite(str(file),panel,[cv.IMWRITE_JPEG_QUALITY,90])
def mkJ(a,b):
 z=items[a['index']-1];v=items[b['index']-1];t=z['end']
 return f"- {z['key']} → {v['key']} · {t:.3f}s · {max(0,t-4):.3f}–{min(total/24,t+4):.3f}s · {z['note']} → {v['note']} · {dialogue.get(a['prior'],'—')} / {dialogue.get(b['prior'],'—')}"
idx=['# 试剪 139 · 审片投影',src.as_posix(),'采用实际整片时间。对白标记是现有原声与剪辑的对位，未另行转写。图片只用于审片。','']
jn=['# 接点 · 左右各四秒','',*(mkJ(a,b)for a,b in zip(rows,rows[1:]))]
text(m/'junctions.md','\n\n'.join(jn))
for sid,ents in byScene.items():
 bounds=[];full=[];one=[];detail=[]
 for r,t in ents:
  k=t['key'];j=r['index'];a,b=r['timeline'];frames=times[j]
  shot=m/'shots'/k
  spec=f"# {j} · {k} · {a/24:.3f}–{b/24:.3f}s\n\n{src.as_posix()}\n\n{t['note']}\n\n{dialogue.get(r['prior'],'')}\n\n剪辑依据见 {r['source']} 帧 {r['frames']}，尾帧不含。{r['reason']}\n"
  text(shot/'spec.md',spec)
  cells=[(x,k.upper())for x in frames];sub=cells[::4]
  card(shot/'sheet4.jpg',cells, min(4,len(cells)))
  card(shot/'sheet1.jpg',sub,min(4,len(sub)))
  one.extend(sub);full.extend(cells)
  detail.extend([cells[0],cells[len(cells)//3],cells[len(cells)*2//3],cells[-1]])
  bounds.extend([cells[0],cells[-1]])
  idx.append(f"- {k} · {t['t']:.3f}–{t['end']:.3f} · {t['note']}")
 card(m/'scenes'/f'{sid}_bounds.jpg',bounds,4,304)
 card(m/'scenes'/f'{sid}_scene1.jpg',one,5,288)
 for j in range(0,len(detail),20):card(m/'scenes'/f'{sid}_look{1+j//20}.jpg',detail[j:j+20],4,336)
 for j in range(0,len(full),30):card(m/'scenes'/f'{sid}_play{1+j//30:02}.jpg',full[j:j+30],5,288)
 text(m/'scenes'/f'{sid}_junctions.md','\n\n'.join(j for j in jn if sid in j))
text(m/'index.md','\n\n'.join(idx))
text(m/'roles/c1.md','# 李逍遥 · 本段可见行动\n\n'+'\n\n'.join(idx[4:]))
for f in m.rglob('*'):
 if f.is_file():cp(f,other/f.relative_to(m))
for j in range(0,len(rows),5):
 detail=[]
 for r,t in zip(rows[j:j+5],items[j:j+5]):
  fr=times[r['index']];detail.extend([(fr[round(q*(len(fr)-1))],t['key'].upper())for q in [0,.33,.67,1]])
 card(qc/'film'/f'page{1+j//5:02}.jpg',detail,4,336)
write(qc/'material.json',dict(sha=sha(src),frames=total,stills={str(j):k for k,j in marks.items()},reviewFrames=sorted(targets),referenceUse='preview-only'))
print('frames',len(targets),'stills',len(marks),'reviews',runs,flush=True)

sound=qc/'film/audio'
sound.mkdir(parents=True,exist_ok=True)
import wave
decoded=ff('-i',str(src),'-vn','-ar',24000,'-ac',1,'-f','s16le','-')
assert len(decoded)>=total*2000
decoded=decoded[:total*2000];c=[]
for j in range(0,len(decoded),480000):
 chunk=decoded[j:j+480000]
 fn=sound/f'{j//48000:03d}-{(j+len(chunk))//48000:03d}.wav'
 with wave.open(str(fn),'wb')as wv:
  wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(24000);wv.writeframes(chunk)
 with wave.open(str(fn),'rb')as v:assert v.readframes(v.getnframes())==chunk
 c.append(dict(file=str(fn),hash=sha(fn),startSeconds=j/48000,seconds=len(chunk)/48000,purpose='审片原声片段，非生成参考'))
write(qc/'clips.json',dict(source=sha(src),sourceType='local edit',rate=24000,audio=c))
sp.run([sys.executable,str(u/'context.py')],check=True)
sys.path.insert(0,str(Path('tools').resolve()))
import review_run
for path in runs.values():assert not review_run.stale_files(review_run.load(Path(path)))
