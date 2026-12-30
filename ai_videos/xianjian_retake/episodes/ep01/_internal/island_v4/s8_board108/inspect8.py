from pathlib import Path
import json,hashlib,subprocess as sp
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];p=d/'previews';b=p/'ep03_spring_ly45/_internal';i=w.parent
def read(f):return json.loads(f.read_bytes())
def save(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
def ff(*args):return sp.check_output(['ffmpeg','-v','error','-nostdin','-y',*map(str,args)])
files=[b/f's38_st{j:02}.png' for j in range(1,10)]+[Path(x['image']) for x in read(p/'s38_review_v1/preview.json')['items']]+sorted((i/'cave140').glob('s38_st*.jpg'))
for j,f in enumerate(files):
 ff('-i',f,'-vf','scale=252:142:force_original_aspect_ratio=increase,crop=252:142','-frames:v',1,w/f't{j:02}.jpg')
ff('-i',w/'t%02d.jpg','-vf','tile=3x6','-frames:v',1,w/'all.jpg')
save(w/'files.json',[f.as_posix() for f in files])
for folder in ['ep03_spring_ly45','s38_review_v1','ep03_lotus_take140','x48_review_s38']:
 for f in (p/folder).glob('*preview.json'):
  z=read(f);print(folder,str(z.get('audio',z.get('video')))[:120],[(x['shot'],round(x['t'],1),x['title'][-8:]) for x in z['items'] if x['chapter']=='s38'][:9])

