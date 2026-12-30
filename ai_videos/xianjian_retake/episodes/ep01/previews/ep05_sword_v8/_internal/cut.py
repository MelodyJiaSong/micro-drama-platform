from pathlib import Path
import json,hashlib,subprocess
w=Path(__file__).resolve().parent.relative_to(Path.cwd());out=w.parent;p=out.parent;e=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
save=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
a=read(p/'ep05_arc_v7/audio_preview.json');items=a['items']
refs={x['name']:x['path'] for i in items for r in i['referencePacks'] for x in r['images']}
from PIL import Image
lines=[]
for j,i in enumerate(items):
 t=round(i['t']*30);end=round(i['end']*30)
 f=w/f'board{j}.png'
 Image.open(i['image']).convert('RGB').resize((1280,720),Image.Resampling.LANCZOS).save(f)
 lines.extend(["file '"+f.name+"'","option framerate 30",f"duration {(end-t)/30:.8f}"])
(w/'frames.txt').write_text('\n'.join(lines+lines[-3:-1])+'\n')
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',w/'frames.txt','-i',a['audio'],'-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-threads','5','-c:a','copy','-t','197.7','-movflags','+faststart',out/'sword.mp4'],check=True)

