from common108 import *
d=E/'previews/ep03_grove_native108';entry=read(d/'preview.json')
assert read(W/'web.json')['sha']==entry['sha256']
nav=D/'2_世界观人设/_internal/review_navigation.json'
sig=sha(nav);data=read(nav);index=next(j for j,x in enumerate(data['sceneCuts'])if x.get('part')=='ep03')
row=dict(id='s31-s33-v108',part='ep03',title='第 3 集 · 渡海入林 · 战至大妖倒地 · 正片审看',path=rel(d))
old=next((x for x in data['sceneCuts']if x['id']==row['id']),None)
if old:assert old['path']==rel(d);old.update(row)
else:data['sceneCuts'].insert(index,row)
shutil.copyfile(nav,W/('nav_'+sig[:12]+'.json'))
assert sig==sha(nav)
save(nav,data)
print(row)

