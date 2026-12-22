from scout import *
import cv2
from score3 import *
F=I/'blade2';w=E/'previews/ep03_forest_blade';m=E/'previews/ep04_lotus_path';r=E/'previews/ep03_rescue_v2';a=E/'previews/ep04_lotus_cinema'
def link(p):return '/episode-preview?path='+rel(p)
def publish(dest,mov,title,part,items,chapters,tag,details,links):
 assert len(items)>0 and items[0]['t']==0 and all(x['end']>x['t'] for x in items)
 for x in items:assert (R/x['image']).is_file()
 video=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',mov]))['streams']
 assert len(video)==2 and abs(float(video[0]['duration'])-items[-1]['end'])<.05 and abs(float(video[1]['duration'])-items[-1]['end'])<.08
 page=dict(title=title,part=part,version=2,lang='zh',video=rel(mov),sha256=sha(mov),duration=items[-1]['end'],tagline=tag,chapters=chapters,items=items,notes=[dict(title='本版说明',items=details)],navigation=[dict(label=l,href=link(x))for l,x in links if(x/'preview.json').exists()])
 wr(dest/'preview.json',page);print(dest.name,len(items),page['duration'])
def score(tid,version,dur,level=-22,start=0):
 path=D/'_internal/music'/('original/%03d.wav'%tid if version=='game' else 'arrangements/%03d/%s/music.wav'%(tid,version))
 src=wav(path)[int(start*sr):];n=round(dur*sr)
 while len(src)<n:
  b=sr;y=np.linspace(0,1,b)[:,None];src=np.concatenate([src[:-b],src[-b:]*(1-y)+src[:b]*y,src[b:]])
 x=src[:n].copy()
 return x*gain(x,level,16)
def blade():
 plan=rd(F/'plan.json');w.mkdir(exist_ok=True);out=w/'_internal';out.mkdir(exist_ok=True)
 foot=[];pairs=[];chapters=[];items=[];files={}
 for k,v in plan.items():
  path=F/(k+'.mp4');blend=F/k/'island.blend'
  files[k]=dict(clip=rel(path),sha256=sha(path),source=rel(blend),source_sha=sha(blend),frames=v['frames'])
  foot.append("file '"+path.name+"'")
  chapter='s%d'%v['n'];chapters.append(dict(id=chapter,title=chapter.upper()+' · '+('先听见，再拔剑迎敌'if v['n']==32 else '避开横扫，近身断藤'),t=v['offset']))
  for j,(name,t,end)in enumerate(zip(v['shots'],v['times'],v['times'][1:]+[v['frames']/24])):
   snap=out/(chapter+'_%02d.jpg'%j);shutil.copy2(F/k/'frames'/('s%04d.jpg'%round((t+end)*12)),snap)
   items.append(dict(shot=snap.stem,title=name,chapter=chapter,t=t+v['offset'],end=end+v['offset'],detail=name,note=name,image=rel(snap),badge='%.2f 秒'%(end-t)))
 (F/'concat.txt').write_text('\n'.join(foot),'utf8')
 y=np.zeros((44*sr,2),'f')
 for tid,ver,t,n in [(70,'A',0,10),(37,'game',9,14),(37,'B',21,18),(77,'game',38,6)]:y[t*sr:(t+n)*sr]+=edge(score(tid,ver,n,-21),.8,1.14)
 sf.write(F/'timing.wav',y/max(1,np.max(np.abs(y))*1.2),sr,subtype='PCM_24')
 mov=w/'forest.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',F/'concat.txt','-i',F/'timing.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',mov],check=True)
 wr(out/'sources.json',files)
 publish(w,mov,'林中遇袭 · 剑战白模','ep03',items,chapters,'两段连续的动作设计，21 秒＋23 秒。白色为逍遥，绿为叶妖，只用一把长剑。音乐仅供审节拍。',['逍遥持剑进林，听到异响才抬剑。第一扑用剑挡，退半步等它再扑。','第二只靠两条藤守住狭路。先挡再伏身，换脚斩断第一条，第二条从背后扫过后近身出剑。','手掌为球形。白模分两段保存，均未送去正式生成。'],[('迷宫实机分镜',m),('救婶修订剪辑',r)])
def nav():
 cards=[('ep04','first-zl75',E/'previews/first_meeting_zl75','初遇 · ZL75 有声分镜'),('ep03','fight-source',E/'previews/ep03_guard_study','四场林战 · 实机动作'),('ep03','rescue-r2',r,'救婶 · 修订试剪'),('ep03','forest-blade',w,'林中剑战 · 白模'),('ep04','lotus-cinema',a,'回头是岸 · 场景设计'),('ep04','lotus-path',m,'回头是岸 · 实机分镜')]
 for path in [A/'_internal/review_navigation.json',A/'_internal/continuity.json']:
  base=path.read_bytes();data=rd(path);rows=data['scenePreviews']
  for part,key,dest,t in cards[::-1]:
   if not(dest/'preview.json').exists():continue
   rows=data['sceneCuts' if dest==r else 'scenePreviews']
   if dest==r:data['scenePreviews']=[z for z in data['scenePreviews']if z['id']!=key]
   item=dict(id=key,path=rel(dest),part=part,title=t,audio=False)
   if not any(v['id']==key for v in rows):rows.insert(next((n for n,x in enumerate(rows)if x.get('part')==part),len(rows)),item)
   else:assert item in rows
  bak=I/('before_rescue_'+path.name)
  if not bak.exists():bak.write_bytes(base)
  tmp=path.with_suffix('.lotus-tmp');wr(tmp,data);assert path.read_bytes()==base;tmp.replace(path)
 for _,key,x,t in cards:
  if not (x/'preview.json').exists():continue
  page=rd(x/'preview.json');page['navigation']=[dict(label=title,href=link(y))for _,_,y,title in cards if y!=x and(y/'preview.json').exists()];wr(x/'preview.json',page)
if __name__=='__main__':
 if not 'nav'in sys.argv:blade()
 nav()
