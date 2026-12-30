from role import *
from study import items
import numpy as np
from playwright.sync_api import sync_playwright
base=w.parent/'card_LY40'
direct='http://127.0.0.1:8779/linger15/'
def cut(file):
 im=np.asarray(Image.open(file).convert('RGB'),dtype=np.float32)
 h,b=im.shape[:2]
 def pos(axis,l):
  m=np.abs(np.diff(im,axis=axis)).mean(axis=2)
  curve=m.mean(axis=1-axis)+np.percentile(m,50,axis=1-axis)
  s=l//2;d=int(l*.04);v=s-d+curve[s-d:s+d].argmax()+1
  return [0,int(v if curve[v-1]>19 else s),l]
 return pos(1,b),pos(0,h)
def study():
 for j,ids in enumerate(items):
  a=w/f'c{j}.png'
  if not a.exists():continue
  xs,ys=cut(a)
  print(a.name,xs,ys)
  for t,id in enumerate(ids):
   x=t%2;y=t//2
   u=min((xs[x+1]-xs[x]-8)//2,(ys[y+1]-ys[y]-8)//3)
   assert u>200
   target=w/'card'/(id+'.png')
   crop(a,[u*2,u*3,(xs[x]+xs[x+1]-2*u)//2,(ys[y]+ys[y+1]-3*u)//2],target)
   promote(target,vdir/target.name)
  ff('-i',a,'-vf','scale=514:-2','-q:v','1',w/f'c{j}.jpg')
def page():
 tags={k:v[0]for k,v in read(base/'brief.json').items()};tags.update(read(base/'names.json'))
 html=(base/'card.html').read_text(encoding='utf8').replace('%%TAGS%%',json.dumps(tags,ensure_ascii=False))
 html=html.replace('LY40-LY31.zip','LY45.zip').replace('仙剑奇侠传　·　人物志','仙剑奇侠传　·　人物志　／　LY45').replace('赵灵儿 · 仙灵岛人物卡','赵灵儿 · LY45 人物卡')
 html=html.replace('<nav><a href="#angles">','<nav><a href="LY45.png">定妆原图</a><a href="#angles">').replace('<div class="hero"', '<a href="LY45.png"><img alt="LY45 正面与双侧面" src="LY45.png" style="margin-top:18px"></a><div class="hero"')
 html=html.replace('两张原照只到腰下。这里补画了白色长裙和浅蓝系带布鞋，供试装审看。','定妆以 LY45 正面与两侧轮廓为准。白色长裙及踝，白布鞋系浅蓝带。').replace('点开照片，可与两张原照并排看。','点击照片，可与 LY45 正面、两侧或笑容样张并排对照。')
 html=html.replace('<button id="LY40">','<button id="A01">LY45 正</button><button id="A04">左</button><button id="A05">右</button><button id="LY40">').replace('for(let id of sets.hero)',"for(let id of [...sets.hero,'A01','A04','A05'])").replace('for(let k of sets.hero)',"for(let k of [...sets.hero,'A01','A04','A05'])")
 html=html.replace("q('#ref').hidden=!pair;","q('#ref').style.objectFit=ref.match(/^A0[145]$/)?'contain':'';q('#ref').hidden=!pair;").replace("q('#show').src=", "q('#show').style.objectFit=key.match(/^A0[145]$/)?'contain':'';q('#show').src=")
 html=html.replace('</style>', '.print #angles .grid img,#angles .grid img{aspect-ratio:1}.print #angles .grid img[alt^="朝"],#angles .grid img[alt^="朝"]{object-fit:contain}#options{flex-wrap:wrap}</style>')
 txt(vdir/'index.html',html)
 with sync_playwright()as rt:
  br=rt.chromium.launch(channel='chrome',headless=True)
  pg=br.new_page(viewport=dict(width=1480,height=1100),device_scale_factor=2)
  pg.goto((vdir/'index.html').as_uri()+'?print=1')
  pg.evaluate('Promise.all([...document.querySelectorAll("main img")].map(im=>im.decode()))')
  for k in ('angles','expressions','card'):pg.locator('main' if k=='card'else '#'+k).screenshot(path=str(vdir/(k+'.jpg')),quality=95)
  br.close()
 ff('-i',vdir/'card.jpg','-vf','scale=610:-2','-q:v',1,w/'card.jpg')
 with zipfile.ZipFile(vdir/'LY45.zip','w')as z:
  for f in vdir.iterdir():
   if f.suffix in ('.png','.html','.jpg'):z.write(f,f.name)
 with zipfile.ZipFile(vdir/'LY45.zip')as z:assert z.testzip()is None and z.read('LY45.png')==src.read_bytes()
 for f in vdir.iterdir():
  if f.is_file():promote(f,stand/f.name)
def record():
 t=card(read(cc))
 f=li/(role+'.md')
 oldtext=f.read_text(encoding='utf8')
 oldtext=oldtext[oldtext.index('## 独立试妆'):].replace('，剧中继续采用 ZL75','')
 put(f,f"""# 赵灵儿 · 仙灵岛少宫主 · LY45

{t['summary']}

{t['evidence']}

> 我叫赵灵儿，你呢？

[人物卡]({direct}) · [正面与双侧面](赵灵儿人物卡_LY45/LY45.png) · [八个角度](赵灵儿人物卡_LY45/angles.jpg) · [九种表情](赵灵儿人物卡_LY45/expressions.jpg) · [全身三视图](views/{sheet.name}) · [实机对照](_internal/game.png)

LY45 为定妆依据。开怀与浅笑分别沿用 LY40、LY31 两张表演样照。全身正面、侧面、背面由同一组静态定妆图拆分。原有配音照旧，[ZL75 转身试镜]({movie.name}) 仅供旧版对照。

## 分镜审看

[十集预览与分镜](http://127.0.0.1:8779/linger15/episodes.html) · [仙灵岛]({host+link(3)}) · [既不回头]({host+link(4)})

"""+oldtext)
if __name__=='__main__':
 for a in sys.argv[1:]:dict(page=page,study=study,record=record)[a]()
