"""把已校验的本版截面图及新复玩原帧登记为勘景资料。保持五向定装和原始试验分开。"""
import hashlib,json
from pathlib import Path
from functools import lru_cache
from PIL import Image
B=Path(__file__).resolve().parent
BASE=B.parent/'yuhang741'
ROOT=Path.cwd()
def read(p):return json.loads(p.read_bytes())
@lru_cache(maxsize=512)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def asset(file,label):
 with Image.open(file)as im:im.verify()
 return dict(label=label,path=file.resolve().relative_to(ROOT).as_posix(),sha256=sha(file))
def capture(label,route,n):
 origin=BASE/'game'/route
 path=origin/'walk.json'
 if route=='lid':
  assert sha(path)==read(BASE/'game/thresholds.json')['lid']
 elif route.startswith('stack'):
  assert sha(path)==next(r['sha256']for r in read(BASE/'game/thresholds.json')['stack']if r['route']==route)
 else:
  record=read(BASE/(route[:-1]+'.json'))
  assert sha(path)==next(r['sha256']for r in record['result']['routes'] if r['route']==route)
 row=read(path)[n]
 p=origin/row['frame']
 assert p.parent==origin and p.stem==f'{n:02}'and p.suffix=='.png'and row['sha256']==sha(p)
 with Image.open(p)as im:assert im.size==(320,200)
 return asset(p,f"复玩 · {label} · 场景 {row['map']} ({row['u']:g}, {row['v']:g})")
def atlas(m,k,floor):
 sources=m/'sections741'
 record=read(sources/(k+'.json'))
 path=m/'inspection'/('atlas_'+k)/(floor+'.jpg')
 logged=read(path.with_suffix('.json'))
 assert record['project']==logged['project']==sha(m/(k+'_689.blend'))
 assert record['layout']==logged['layout']==sha(m/(k+'_layout.json'))
 assert record['file']==sha(sources/(k+'.npz'))and logged['program']==sha(B/'atlas741.py')
 assert record['code']==sha(B/'section741.py')and logged['image']==sha(path)
 assert all(sha(m/q)==h for q,h in logged['source'].items())
 assert logged['stature']==1.77 and logged['shoulder']==.55 and len(logged['samples'])>=5
 with Image.open(path)as im:assert im.size==(2460,1600)
 title={'yard':'门前、井台与街口','floor1':'一楼门洞与穿堂走位','floor2':'二楼回廊与跨层落点'}[floor]
 return asset(path,'校核图 · '+title)
recaptures={
 'inn':[('客栈正门','inn1',0),('井边与衣盆','inn1',1),('西舍外','inn1',60)],
 'hall':[('大娘卧房外','hall1',0),('厨房入口','hall1',53),('过门入厨廊','hall1',54)],
 'loft':[('西端梯头','loft1',0),('东段盆花','loft1',16),('从回廊看柜台','loft1',25)],
 'kitchen':[('廊内','kitchen1',13),('菜案与灶','kitchen1',19)],
 'sickbed':[('卧床与枕边陈设','sickbed1',9),('南门出房','sickbed1',26),('卧房门外的一楼大堂','sickbed1',27)],
 'store':[('柴垛与陶坛','store1',13),('踏木起点','stack1',4),('踏木上段与杆','stack1',8)],
 'bed':[('床脚与书案','lid',0),('床脚机关互动后','lid',20),('矮格盘与西墙','bed1',14)],
 'west':[('门内桌椅','west1',0),('挂画与书架','west1',16)],
 'middle':[('桌边与门口','middle1',0),('帐床','middle1',9)],
 'lower':[('相邻厨廊，室内为补景','kitchen1',13)],
 'annex':[('相邻梯脚，室内为补景','hall1',0)]}
def include(m,k,c,field):
 assert field['hash']==sha(m/(k+'_689.blend'))
 floor='yard' if c=='inn' else 'floor2' if c in ('west','middle','bed','loft') else 'floor1'
 draws=[atlas(m,k,floor)]
 if c in ('bed','store'):
  draws.append(atlas(m,k,'floor2'if floor=='floor1'else 'floor1'))
 primary=[];seen=set()
 for row in [*draws,*[capture(*rec)for rec in recaptures[c]],*field['files']]:
  p=Path(row['path'])
  assert p.is_relative_to(Path('ai_videos/xianjian_retake/2_世界观人设/_internal'))and '..'not in p.parts
  assert sha(p)==row['sha256']
  if row['sha256'] in seen:continue
  primary.append(row);seen.add(row['sha256'])
 assert len({r['label'] for r in primary})==len(primary)
 field['files']=primary
 field['note']+=' 校核图中每格一米，紫色标记为身高 1.77 米、肩宽 0.55 米的静态替身。'
 if k=='yuhang_after':
  field['note']+=' 实机打斗后三席仍在原位。中席倒凳、翻杯和泼茶是影视置景，用来区分两个剧情状态。'
if __name__=='__main__':
 import sys
 m=B/sys.argv[1]
 for k,group in [('yuhang',read(m/'selection.json')),('yuhang_after',read(m/'variants.json')['yuhang_after'])]:
  for c in group:
   f=dict(hash=sha(m/(k+'_689.blend')),files=[],note='')
   include(m,k,c,f)
   print(k,c,len(f['files']),flush=True)
