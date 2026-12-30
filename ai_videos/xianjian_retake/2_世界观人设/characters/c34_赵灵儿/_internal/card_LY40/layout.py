from export import *
folder=w/'local_layout'
folder.mkdir(exist_ok=True)
for k in chosen+list(tasks):
 f=src(k)
 if f.exists():shutil.copyfile(f,folder/(k+'.png'))
tags={k:t[0]for k,t in tasks.items()}
html=(w/'card.html').read_text(encoding='utf8').replace('%%TAGS%%',json.dumps(tags,ensure_ascii=False))
html=html.replace('items.forEach((id,n)=>{','items.filter(id=>'+json.dumps([p.stem for p in folder.glob('*.png')])+'.includes(id)).forEach((id,n)=>{')
(folder/'index.html').write_text(html,encoding='utf8')
render(folder)

