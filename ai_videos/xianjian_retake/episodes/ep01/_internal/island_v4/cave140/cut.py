from pathlib import Path
import subprocess as sp,json,hashlib,cv2
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];p=d/'previews';g=d.parents[1]/'0_research/game_capture/_internal'
read=lambda f:json.loads(f.read_text('utf8'))
def dump(f,o):f.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
def export(q,title,tag,items,chapters,vid):
 h=sha(vid)
 for j,x in enumerate(items):x['end']=items[j+1]['t'] if j+1<len(items) else x['end']
 z=dict(version=3,part='ep03',lang='zh',title=title,tagline=tag,duration=items[-1]['end'],video=vid.as_posix(),sha256=h,editVersion=h[:12],referenceUse='preview-only',items=items,chapters=chapters)
 dump(q/'preview.json',z);print(q,h,len(items),z['duration'])
if __name__=='__main__':
 z=read(p/'ep03_lotus_take139/preview.json');assert sha(z['video'])==z['sha256']
 q=p/'ep03_lotus_take140';q.mkdir(exist_ok=True);vid=q/'water.mp4'
 # Frames of v139, end exclusive. No reverse text in a shot containing the reader.
 segments=[(0,1304,''),(1572,2107,''),(2204,2596,''),(2596,2662,'crop=896:504:22:0,'),(2662,2700,'crop=702:212:284:502,'),(2700,2728,'crop=832:468:108:0,'),(2728,2751,''),(2751,2772,'crop=864:486:150:0,')]
 f=[];parts=''
 for j,(a,b,flt) in enumerate(segments):
  f.append(f'[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,{flt}scale=1280:720:flags=lanczos,setsar=1[v{j}]')
 for j,(a,b) in enumerate([(0,1304),(1572,2107),(2204,2772)]):
  f.append(f'[0:a]atrim=start_sample={a*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS,afade=t=in:d=0.025,afade=t=out:st={(b-a)/24-.035}:d=0.035[a{j}]')
 f+=[''.join(f'[v{j}]' for j in range(len(segments)))+'concat=n=8:v=1:a=0[v]','[a0][a1][a2]concat=n=3:v=0:a=1[a]']
 sp.run(['ffmpeg','-v','error','-y','-i',z['video'],'-filter_complex',';'.join(f),'-map','[v]','-map','[a]','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15','-c:a','aac','-b:a','256k','-movflags','+faststart',vid],check=True)
 rows=[];ch=[];cap=cv2.VideoCapture(str(vid))
 for x in z['items']:
  a=round(x['t']*24);b=round(x['end']*24)
  if 1304<=a<1572 or 2107<=a<2204:continue
  offset=(268 if a>=1572 else 0)+(97 if a>=2204 else 0)
  x['t']=(a-offset)/24;x['end']=(b-offset)/24
  if not ch or ch[-1]['id']!=x['chapter']:
   key=x['chapter'];ch.append(dict(id=key,t=x['t'],title={'s36':'S36 · 第四尊与第五尊','s37':'S37 · 断锤与亮砖','s38':'S38 · 仙灵洞天'}.get(key,next(c['title']for c in z['chapters']if c['id']==key))))
  if x['chapter']=='s38':
   x['detail']=x['note']={'st1':'桃林里收步。','st2':'他俯身看向石面，画面只留视线和石沿。','st4':'切至逍遥视点，正读石上四字。','st5':'逍遥转头，望向远桥。'}[x['shot']]
   t=w/(x['key']+'.jpg');cap.set(1,round(x['t']*24)+10);ok,im=cap.read();assert ok;cv2.imwrite(str(t),im);x['image']=t.as_posix()
  rows.append(x)
 cap.release();assert not any(t in str(rows)for t in ('回头是岸','菩萨','观音','座铭'))
 dump(w/'cuts.json',segments)
 export(q,'仙灵岛 · 六像破阵','试剪 140 · 第三击直切第四击，断锤后亮砖引路',rows,ch,vid)
