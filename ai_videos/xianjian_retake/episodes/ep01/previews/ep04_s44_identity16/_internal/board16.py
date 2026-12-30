from playwright.sync_api import sync_playwright
from pathlib import Path
import json,hashlib
from PIL import Image, ImageChops
z=Path(__file__).resolve().parent
art=z.parents[4]/'2_世界观人设/characters'
x=art/'_internal/casting/G001/v6/X48.png'
photos=[x,z/'cast/active/sorrow.png',z/'cast/active/anger.png']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(x)=='6e88e009faef0214161041c24a75430355efa3677afc8af2b1e11080cf845e31'
w,h=Image.open(x).size
print([Image.open(p).size for p in photos])
html=z/'cast/board.html'
html.write_text(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;display:flex}}img{{width:{w}px;height:{h}px;object-fit:contain;display:block}}</style>'+''.join(f'<img src="{p.as_uri()}">' for p in photos),'utf8')
out=z/'cast/xiaoyao_faces.png'
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',args=['--force-color-profile=srgb'])
 page=br.new_page(viewport={'width':w*3,'height':h})
 page.goto(html.as_uri())
 assert page.locator('img').evaluate_all('imgs=>imgs.every(i=>i.naturalWidth>0)')
 page.screenshot(path=str(out));br.close()
diff=ImageChops.difference(Image.open(out).crop((0,0,w,h)).convert('RGB'),Image.open(x).convert('RGB'))
print('X48 left panel difference',diff.getextrema())
assert diff.getbbox() is None
files=photos+[out,art/'c1_李逍遥/_internal/recast_X48/eye_review/X48B.png',art/'c34_赵灵儿/赵灵儿人物卡_LY45/LY45.png',z/'cast/linger_views.png']
(z/'cast/sources.json').write_text(json.dumps({p.relative_to(Path.cwd()).as_posix():sha(p) for p in files},ensure_ascii=False,indent=2),'utf8')

