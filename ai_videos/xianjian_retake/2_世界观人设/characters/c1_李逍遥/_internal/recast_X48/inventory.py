from common48 import *
from playwright.sync_api import sync_playwright
from html import escape
from PIL import Image
def gather():
 items=[]
 for s in read(sb)['scenes']:
  sid=int(s['id'][1:])
  for h in s['shots']:
   for ix,v in enumerate([h['image']]+h.get('inserts',[])):
    p=root/v['path'];key=f"{s['id']}_{h['id']}"+(f"_{ix}" if ix else '')
    items.append(dict(key=key,sid=sid,code=len(items)+1,src=rel(p),cast=h['cast'],review=h.get('reviewOnly',False),beat=v.get('label',h['point']),action=h['action']))
 save(ward/'inventory.json',items)
 return items
def sheet(items,name,cols=6,w=186,rows=10,source='src'):
 cache=ward/'proof';cache.mkdir(exist_ok=True)
 n=cols*rows
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome',headless=True)
  pg=br.new_page(viewport={'width':cols*w,'height':int((w*9/16+21)*rows)+25})
  for i in range(0,len(items),n):
   html='<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{background:#141415;color:#fff;font:14px Consolas;display:grid;grid-template-columns:repeat('+str(cols)+',1fr)}img{display:block;width:100%;height:'+str(round(w*9/16))+'px;object-fit:contain}p{height:21px;padding:2px 4px;white-space:nowrap;overflow:hidden}</style>'
   for row in items[i:i+n]:
    f=root/row[source]
    html+=f'<div><img src="{f.as_uri()}"><p>{row["code"]} {row["key"]}</p></div>'
   path=cache/(name+str(i//n+1)+'.html');txt(path,html)
   pg.goto(path.as_uri());pg.wait_for_function('()=>Array.from(document.images).every(t=>t.complete&&t.naturalWidth>0)')
   pg.locator("body").screenshot(path=str(path.with_suffix(".jpg")),type="jpeg",quality=90)
   print(path.name,flush=True)
  br.close()
if __name__=='__main__':
 items=gather()
 pick=[i for i in items if not i['review']]
 print(len(items),len(pick),len({i['src']for i in pick}),flush=True)
 sheet(pick,'story')

