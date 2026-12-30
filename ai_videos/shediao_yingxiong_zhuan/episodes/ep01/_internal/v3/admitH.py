from edition import *
import shutil,os
for pl in sys.argv[1:]:
 root=(V/'sets'/pl).resolve()
 assert root.parent.resolve()==(V/'sets').resolve()and not root.is_symlink()
 old=root/'beforeH';source=root/'takeH'
 spec=get(source/'scene.json')
 assert sha(source/(pl+'.blend'))==spec['model']==get(source/'contacts/binding.json')['model']
 if get(root/'scene.json')['model']==spec['model']:
  print('current',pl);continue
 assert sha(root/(pl+'.blend'))==get(root/'scene.json')['model']==spec['contactPass']['from']
 assert not old.exists()
 for folder in ('film','white','ink'):
  path=root/folder
  if path.exists():
   batch=get(path/'batch.json')
   assert all((path/('%04d.jpg'%f)).is_file()for f in range(1,batch['frames']+1)),folder+' 正在渲染，稍后再改'
 assert not (root/'film').exists()and not (root/'ink').exists()
 old.mkdir()
 for suf in (pl+'.blend','scene.json'):
  shutil.copy2(root/suf,old/suf)
  assert sha(root/suf)==sha(old/suf)
 for name in ['master','raster','raycheck.json','proximity.json','white']:
  src=root/name
  if src.is_symlink():raise ValueError(name)
  assert src.resolve().parent==root and (old/name).resolve().parent==old.resolve() and old.resolve().parent==root
  if src.exists():src.rename(old/name)
 for name in (pl+'.blend','scene.json'):
  tmp=root/('checked.'+name);shutil.copy2(source/name,tmp)
  assert sha(tmp)==sha(source/name)
  tmp.replace(root/name)
 assert sha(root/(pl+'.blend'))==get(root/'scene.json')['model']
 print('动作更新',pl,spec['contactPass']['shots'])
