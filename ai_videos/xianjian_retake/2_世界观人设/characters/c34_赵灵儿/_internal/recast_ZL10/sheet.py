from study import *
from playwright.sync_api import sync_playwright
from html import escape
stage=work/'compare'
def data(female,k):
 if female:
  title='赵灵儿'
  style={'A':'晴光初见','B':'清灵俏丽','C':'温婉出尘'}[k]
  tag='ZL10 '+k
  base=src if k=='A' else stage/k/('ZL10'+k+'.png')
  angles=work/'views'/(li.name+'_views.png')if k=='A'else stage/k/(k+'_6.png')
  imgs=[work/'expressions'/('ZL10_'+str(i)+'.png')if k=='A'else stage/k/(k+'_'+str(i)+'.png') for i in range(6)]
  names=['平静','好奇','喜悦','警觉','委屈','护人']
  trg=stage/('ZL10_'+k+'_all')
 else:
  title='李逍遥'
  style={'A':'自然舒展','B':'眉眼机敏','C':'明朗浅笑'}[k]
  tag='X48 '+k
  base=eye/('X48'+k+'.png')
  angles=eye/k/(k+'_6.png')
  imgs=[eye/k/(k+'_'+str(i)+'.png')for i in [0,1,2,3,4,5]]
  names=['平静','会心一笑','露齿笑','警觉','惦念','侧脸']
  trg=eye/('X48_'+k+'_all')
 return title,style,tag,[base,angles]+imgs,['定妆近照','正面　／　侧面　／　背面']+names,trg
def make(pg,female,k):
 title,style,tag,paths,names,trg=data(female,k)
 if any(not p.is_file()for p in paths):return
 html='''<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{background:#f8f7f3;color:#17333a;padding:35px 42px;font-family:"Microsoft YaHei",sans-serif}header{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #b8c6c7;padding-bottom:23px;margin-bottom:22px}header div{display:flex;gap:25px;align-items:center}h1{font:600 48px "STKaiti","KaiTi",serif;letter-spacing:5px}strong{font-size:27px;font-weight:500;letter-spacing:3px}b{font:600 33px "Consolas";color:#167371;letter-spacing:1px}section,main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:17px}section figure+figure{grid-column:span 2}section{margin-bottom:16px}figure img{width:100%;height:505px;object-fit:contain;display:block;background:#efeee9}section figure+figure img{background:#e6e3e0}figcaption{display:flex;justify-content:center;font-size:21px;font-weight:500;letter-spacing:3px;margin:11px 0 4px}footer{margin-top:18px;padding-top:20px;display:flex;justify-content:space-between;color:#48656a;border-top:1px solid #b8c6c7;font-size:18px;letter-spacing:2px}</style><header><div><h1>'''+title+'</h1><strong>'+style+'</strong></div><b>'+tag+'</b></header><section>'
 for i,(path,name)in enumerate(zip(paths,names)):
  if i==2:html+='</section><main>'
  html+='<figure><img src="'+path.as_uri()+'"><figcaption>'+name+'</figcaption></figure>'
 html+='</main><footer><span>仙剑奇侠传　／　人物试装</span><span>仅供选角审看</span></footer>'
 txt(trg.with_suffix('.html'),html)
 pg.goto(trg.with_suffix('.html').as_uri())
 pg.wait_for_function('()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
 pg.locator('body').screenshot(path=str(trg.with_suffix('.jpg')),quality=97,type='jpeg')
 print('sheet',trg.stem,flush=True)
def gallery(pg,paths,trg,n=3,height=246):
 if not all(f.exists()for f in paths):return
 pg.set_viewport_size({'width':n*(int(height*.8)+5),'height':1450})
 html='<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{display:grid;grid-template-columns:repeat('+str(n)+',1fr);gap:3px;background:#eed}img{height:'+str(height)+'px;width:100%;object-fit:contain}</style>'
 for p in paths:html+='<img src="'+p.as_uri()+'">'
 txt(trg.with_suffix('.html'),html)
 pg.goto(trg.with_suffix('.html').as_uri())
 pg.wait_for_function('()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
 pg.locator('body').screenshot(path=str(trg.with_suffix('.jpg')),quality=94,type='jpeg')
if __name__=='__main__':
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome')
  pg=br.new_page(viewport={'width':1332,'height':2010},device_scale_factor=1.5)
  small=br.new_page()
  for fem in [False,True]:
   for k in letters:
    if data(fem,k)[5].with_suffix('.jpg').exists() and 'force'not in sys.argv:continue
    make(pg,fem,k)
   gallery(small,[data(fem,k)[5].with_suffix('.jpg')for k in letters],work/('all'+str(fem)),3,545)
  gallery(small,[data(True,k)[3][0]for k in letters],work/'female_heads',3,342)
  br.close()

