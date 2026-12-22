from choose import *
from PIL import Image
from zipfile import ZipFile,ZIP_STORED
from playwright.sync_api import sync_playwright
from html import escape
def copyfile(f,q):
 if not q.exists():shutil.copy2(f,q)
 assert sha(f)==sha(q)
 return q
def rename(files):
 return [copyfile(f,v/f'ZB{i}.png') for i,f in enumerate(files,1)]
def picturegrid(name,items,dim):
 n,width,height=dim
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome')
  pg=br.new_page(viewport={'width':n*width+20,'height':round((height+56)*((len(items)+n-1)//n)+189)})
  style='*{margin:0;box-sizing:border-box}body{background:#f2f4f1;color:#1b373c;font:16px "Microsoft YaHei",sans-serif;padding:10px}main{display:grid;grid-template-columns:repeat('+str(n)+',1fr)}div{padding:6px}img{width:100%;height:'+str(height)+'px;object-fit:contain;background:#e7ece9;display:block}h1{font-family:"SimSun";letter-spacing:3px;font-size:34px;padding:19px 7px 10px}p{margin:0 7px 12px;color:#4f6765;font-size:17px}span{padding:7px 0 6px;display:block}b{font-family:"Consolas";color:#196267;font-size:20px}section{display:inline-block;vertical-align:top;width:220px}figure{display:flex;padding-bottom:5px}small{padding-left:12px;font-size:16px;color:#345351}'
  html='<meta charset="utf-8"><style>'+style+'</style><h1>赵灵儿 · 水月宫</h1><p>左侧为已选原图 Z75　／　右侧为本轮候选</p><main>'
  for f,note in items:
   html+='<div><figure style="gap:3px"><img style="width:calc(50% - 2px)" src="'+og.as_uri()+'"><img style="width:calc(50% - 2px)" src="'+f.as_uri()+'"></figure><span><b>Z75  /  '+f.stem+'</b><small>'+note+'</small></span></div>'
  path=p/(name+'.html');path.write_text(html+'</main>',encoding='utf8')
  pg.goto(path.as_uri());pg.wait_for_function('()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
  pg.locator('body').screenshot(path=str(v/(name+'.jpg')),quality=94,type='jpeg')
  br.close()
def gallery():
 originals=[v/('ZB'+str(i)+'.png') for i in range(1,11)]
 for f in originals:
  with Image.open(f)as im:assert im.width>=800 and .74<im.width/im.height<.85,(f,im.size)
 assert len(set(sha(f)for f in originals+[og]))==11
 pics=rename(originals)
 copyfile(og,v/'Z75.png')
 items=list(zip(pics,[q[0]for q in designs]))
 picturegrid('Z75-vs-ZB',items,(2,688,417))
 ff('-i',v/'Z75-vs-ZB.jpg','-vf','scale=900:-2','-q:v',2,p/'review.jpg')
 prev=read(casting/'v9/_internal/index.json')
 if not (p/'previous.json').exists():save(p/'previous.json',read(casting/'index.json'))
 data=read(p/'previous.json');assert data['edition']=='v9'
 data['edition']='v10'
 face=next(role for role in data['roles'] if role['character'].startswith('c34_'))
 face['caption']='Z75 已选原图 · ZB1–ZB10 新候选 · 已保留 ZF、ZL 两轮 · 点「并排看」切换两边照片'
 prior=face['options'][1:]
 face['options']=[dict(code='Z75',trait='原选角照',note='上一轮已选。清澈含笑，蓝白衣装和双髻作为这轮的造型基准。',sha256=sha(og))]
 for i,(f,name)in enumerate(items):
  face['options'].append(dict(code=f.stem,trait=name,note=designs[i][1],sha256=sha(f)))
 for t in prior:
  copyfile(casting/'v9'/(t['code']+'.png'),v/(t['code']+'.png'))
 face['options'].extend(prior)
 for role in data['roles']:
  if role is face:continue
  for opt in role['options']:
   fn=opt['code']+'.png';copyfile(casting/'v9'/fn,v/fn)
 save(p/'index.json',data)
 with ZipFile(v/'Z75-ZB1-ZB10.zip','w',compression=ZIP_STORED)as z:
  for f in [v/'Z75.png']+pics+[v/'Z75-vs-ZB.jpg']:z.write(f,f.name)
 with ZipFile(v/'G189-cast.zip','w',compression=ZIP_STORED)as z:
  for role in data['roles']:
   for t in role['options']:
    f=v/(t['code']+'.png');z.write(f,role['name']+'/'+f.name)
 print('ready',len(pics),len(data['roles']))
if __name__=='__main__':gallery()

