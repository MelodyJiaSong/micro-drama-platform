from pathlib import Path
import json,sys,re,hashlib,shutil
work=Path(__file__).resolve().parent
ep=work.parents[1]
root=ep.parents[3]
sys.path.insert(0,str(root))
sys.path.insert(0,str(root/'specs/development/ai_video_management/_internal/eval_suite/cases/pal_ep01_v2'))
from contract import BASE,NEXT,ASSETS,cues,read,save,expected,frame_key,sha,short
def rel(f):return Path(f).relative_to(root).as_posix()
src=work/'previous'
def bg(n):return next((ASSETS/'background').glob(f'*/bg{n}_*/bg{n}_*.png'))

if __name__=='__main__':
    from PIL import Image,ImageDraw
    ids=[88,89,90,28,29,3,26,31,32,33,30,18,14,6,25,7]
    s=Image.new('RGB',(1200,4*180))
    for i,n in enumerate(ids):
        im=Image.open(bg(n)); im.thumbnail((300,164));x,y=i%4*300,i//4*180
        s.paste(im,(x,y));ImageDraw.Draw(s).text((x+1,y+164),str(n))
    s.save(work/'locations.jpg')
    for name in ['filming.json','prompts.json','storyboard/storyboard.json']:
        dst=src/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists():shutil.copyfile(ep/name,dst)
    f=read(src/'filming.json')
    print(f.keys(),str(f['content']['scenes'][0]['shots'][0])[:360])
    s=read(src/'storyboard/storyboard.json')
    print(s.keys(),str(s['scenes'][0])[:620])
    print(read(ASSETS/'_internal/continuity.json')['preview'])
    print(' '.join(x.name for x in (ASSETS/'props').glob('p27*')))

