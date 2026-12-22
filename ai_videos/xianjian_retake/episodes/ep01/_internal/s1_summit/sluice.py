from stormscript import *
from viewer import ask
import copy
delta=work/'sluice';delta.mkdir(exist_ok=True)
vault=delta/'before';vault.mkdir(exist_ok=True)
prevCut=ep/'previews/s1_storm_cut'
prevEdit=work/'rain/edit'
board=read(bp);book=read(cc)
def original(n):
 return root/next(r['path']for j in read(vault/'prompts.json')['content']['scenes'][0]['groups']for r in j['refs']if r['key'].startswith(n+'_'))
aunt=root/get(read(vault/'continuity.json'),'c2')['images'][1]['path']
aunt3=original('c2')
room=original('bg28')
river=root/get(read(vault/'continuity.json'),'drealm')['images'][3]['path']
oldframe=root/get(read(vault/'continuity.json'),'hatch')['images'][0]['path']
oldstop=root/get(read(vault/'continuity.json'),'wedge')['images'][0]['path']
woman=witch/'_internal/elder/matron.png'
ravine=river.parents[1]/'abyss/ravine.png'
pin=oldstop.parent/'_internal/pin/lock.png'
door=oldframe.parent/'_internal/recess/lid.png'
flat=original('bg3').parent/'_internal/recess/room.png'
def show(files,name='test',width=350,height=275,cols=3):
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome')
  page=br.new_page(viewport={'width':(width+3)*cols,'height':height+12})
  html='<meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{display:grid;grid-template-columns:repeat('+str(cols)+',1fr);background:#1e2020;color:white;gap:3px;font:12px Microsoft YaHei}img{width:'+str(width)+'px;height:'+str(height)+'px;object-fit:contain;display:block}</style>'
  for f in files:html+='<div><img src="'+f.as_uri()+'">'+f.name+'</div>'
  p=delta/(name+'.html');p.write_text(html,encoding='utf8')
  page.goto(p.as_uri());page.wait_for_function('()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
  page.locator('body').screenshot(path=str(delta/(name+'.jpg')),type='jpeg',quality=94);br.close()
if __name__=='__main__':
 show([aunt,ghost,river,room,original('bg3'),oldframe])
 print(woman,ravine,pin,door)

