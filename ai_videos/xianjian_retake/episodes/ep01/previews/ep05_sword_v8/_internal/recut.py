from pathlib import Path
import json,hashlib,subprocess
w=Path(__file__).resolve().parent.relative_to(Path.cwd());out=w.parent;p=out.parent;e=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
save=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
a=read(p/'ep05_arc_v7/audio_preview.json');items=a['items']
refs={x['name']:x['path'] for i in items for r in i['referencePacks'] for x in r['images']}
a['cues']=[c for c in a['cues'] if c['voice']!='061_2']
items[20]['subtitle']=items[20]['subtitle'].split('　')[0]
for r in items+a['chapters']+a['cues']:
 for k in ('t','end'):
  if r.get(k,0)>110:r[k]=round(r[k]-6,5)
a['duration']=191.7
lines=[]
for j,i in enumerate(items):
 t=round(i['t']*30);end=round(i['end']*30)
 lines.extend([f"file 'board{j}.png'","option framerate 30",f"duration {(end-t)/30:.8f}"])
(w/'frames.txt').write_text('\n'.join(lines+lines[-3:-1])+'\n')
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',w/'frames.txt','-i',a['audio'],'-filter_complex','[1:a]asplit[pre][post];[pre]atrim=end=104.68[x];[post]atrim=start=110.58,asetpts=PTS-STARTPTS[y];[x][y]acrossfade=d=0.1:c1=tri:c2=tri,afade=t=out:st=191.32:d=0.37[m]','-map','0:v','-map','[m]','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-threads','5','-c:a','aac','-b:a','224k','-t','191.7','-movflags','+faststart',out/'sword.mp4'],check=True)
