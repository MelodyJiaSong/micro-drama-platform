"""从候选清单导出仅含两个客栈实例的隔离测试目录。比较前后摄像机使用同一签名。"""
from catalog698 import *
from tools import open_environment as oe
import runpy,shutil
ver=sys.argv[1];m=R/ver
active='--active'in sys.argv
g=reg if active else runpy.run_path(str(R/'publishInn698.py'))['reg']
tmp=root/'.audit/inn698lab'/ver
owner=tmp/d
assert tmp.resolve().is_relative_to((root/'.audit/inn698lab').resolve()) and ver[1:].isdigit()
gr={k:v for k,v in g.items() if k in ('drama',)}
gr['buildings']={k:g['buildings'][k]for k in sorted(STATES)}
gr['environments']={k:g['environments'][k]for k in sorted(CARDS)}
refs={b[t]['id'] for b in gr['buildings'].values()for t in ('blender','layout')}
gr['assets']=[a for a in g['assets'] if a['id'] in refs]
assert len(gr['assets'])==4
lab=root if active else tmp
if not active:
 for a in gr['assets']:
  orig=Path(a['path']);dest=tmp/orig
  assert orig.is_relative_to(m)and dest.resolve().is_relative_to(owner.resolve())and sha(orig)==a['sha256']
  if '--release'in sys.argv:
   if dest.is_file()and sha(dest)==a['sha256']:dest.unlink()
  elif not dest.is_file()or sha(dest)!=a['sha256']:
   assert not dest.exists()
   dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(orig,dest)
 if '--release'in sys.argv:print('已清理本人临时副本');sys.exit()
 save(tmp/regpath,gr)
key='active'if active else 'proposed'
deck={}
for k,site in gr['buildings'].items():
 rec=deck[k]=dict(project=site['blender']['sha256'],layout=site['layout']['sha256'],scene=site['scene'],cards={})
 for card,nm in site['cameras'].items():
  angles=read(m/(k+'_'+('' if card=='bed'else card)+'views.json'))
  assert set(angles)==set('front wide side reverse plan'.split()+oe.INN_DETAIL_ANGLES.get(card,'').split()), (k,card)
  rec['cards'][card]={}
  for a,view in dict(angles,default={'camera':nm}).items():
   path,sc,camera=oe.resolve(lab,d.name,k,card,a)
   assert camera==view['camera'] and sc==site['scene']and path==(lab/m/(k+'_689.blend')).resolve()
   rec['cards'][card][a]=view
 bad=['xx','front,','../../','front.py','未登记']
 for a in bad:
  try:oe.resolve(lab,d.name,k,'loft',a)
  except ValueError:continue
  raise ValueError('未登记的机位通过')
 print(key,k,'cameras',sum(len(v)for v in rec['cards'].values()))
save(tmp/(key+'.json'),deck)
if active:assert read(tmp/'proposed.json')==deck

