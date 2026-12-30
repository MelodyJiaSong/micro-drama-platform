"""室内、院落、柴房共用修订记录的交叉校验。只读，保留之前的每一层。"""
from pathlib import Path
from functools import lru_cache
import json,math,hashlib
B=Path(__file__).resolve().parent
def read(f):return json.loads(f.read_bytes())
@lru_cache(maxsize=160)
def digest(path,size,stamp):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(path):
 q=path.stat();return digest(path,q.st_size,q.st_mtime_ns)
def inspect(m,k):
 m=Path(m).resolve()
 assert m.parent==B and k in ('yuhang','yuhang_after')
 prev=B/'m50';r=m
 def layer(d):
  a=read(d/(k+'_daylight.json'))
  assert sha(d/(k+'_689.blend'))==a['project']
  assert sha(d/(k+'_layout.json'))==a['desk']
  assert all(sha(d/f)==signature for f,signature in a['packs'].items())
  assert all(sha(B/f)==signature for f,signature in a['programs'].items())
  return a
 def pair(dst,parent,file):
  a=layer(dst);b=layer(parent)
  assert a['program']==sha(B/file) and a['original']==b['project']
  assert a['finish']==sha(dst/(k+'_finish.json'))
  art=read(dst/(k+'_finish.json'))
  assert b['project']==art['source'] and b['geometry']==art['originalGeometry']
  assert len(art['assignment'])==sum(art['rooms'].values())==sum(art['counts'].values())
  assert len(set(art['assignment'].values()))==art['shaderCount']
  return a,b,art
 g=layer(B/'m48')
 assert g['program']==sha(B/'finishCourtyard729.py') and g['original']==sha(B/'m46'/(k+'_689.blend'))
 u,w,old=pair(prev,B/'m48','insideFinal729.py')
 assert w['packs']==u['packs'] and w['desk']==u['desk']
 a,b,art=pair(m,prev,'build741.py')
 assert b==u and a['correction']==sha(m/(k+'_correction.json'))==a['changes']['current']['log']
 mod=read(m/(k+'_correction.json'));stage=mod['staging']
 assert stage['from']==b['project'] and stage['packs']==a['packs']
 assert stage['program']==sha(B/'pack741.py') and stage['updates']==sha(m/'roomtone.json')
 first=stage['preceding'];timber=read(m/'timber.json');tone=read(m/'roomtone.json')
 assert first['from']==stage['from']and first['program']==sha(B/'refreshLib741.py')and first['updates']==sha(m/'timber.json')
 assert timber['program']==sha(B/'kindling741.py')and timber['annualRings']==sha(B/'grain692.py')
 assert timber['source']==b['packs']['store_module689.blend']
 assert timber['module']==sha(m/'wood_stage/store_module689.blend')==first['packs']['store_module689.blend']
 assert first['packs']['bed_module689.blend']==b['packs']['bed_module689.blend']
 assert sum(z['logs'] for z in timber['changes'].values())==732
 assert tone['program']==sha(B/'roomtone741.py')
 for name in ('bed','store'):
  target=name+'_module689.blend';p=tone['changes'][name]
  assert p['source']==first['packs'][target] and p['module']==a['packs'][target]
  assert len(p['geometry'])==64 and len(p['materials'])>=5 and len(p['lights'])>=2
 grain=read(m/'continuous_grain.json');original=read(prev/'continuous_grain.json')
 assert grain['surfaceBase']==original['module']and grain['grainRecord']==sha(prev/'continuous_grain.json')
 assert grain['module']==a['packs']['bed_module689.blend']and grain['surfaceProgram']==tone['program']
 assert all(grain[key]==oldVal for key,oldVal in original.items() if key!='module')
 for f in ('pins.json','store_pins.json',k+'_delta.json'):assert sha(prev/f)==sha(m/f)
 assert mod['revision']==m.name and mod['camera']==sha(m/'camera741.json')
 cams=read(m/'camera741.json')['settings']
 layouts=[read(q/(k+'_layout.json'))for q in (prev,m)]
 assert layouts[0].keys()==layouts[1].keys()
 for c,v in layouts[0].items():
  twin=layouts[1][c]
  assert v['materials']==twin['materials']and v.keys()==twin.keys() and v['views'].keys()==twin['views'].keys()
  assert v['anchors'].keys()==twin['anchors'].keys()
  for pin,row in v['anchors'].items():
   if c=='inn'and pin=='巷尾乔木6':
    a1=twin['anchors'][pin]
    assert row[0]==a1[0] and row[2:]==a1[2:] and abs(a1[1]-1.958)<.001
   else:assert row==twin['anchors'][pin]
  views=read(m/(k+'_'+(''if c=='bed'else c)+'views.json'))
  for key,oldcam in v['views'].items():
   now=twin['views'][key];label=c+'_'+key
   assert views[key]==now and now['camera']==oldcam['camera']
   if label not in cams:
    assert oldcam==now
    continue
   cfg=cams[label];eye,aim,lens=cfg['position']
   assert math.dist(eye,now['eye'])<.002 and math.dist(aim,now['target'])<.002 and abs(lens-now['lens'])<.002
   assert now==mod['views'][now['camera']]['after']
   if 'degrees'in cfg:
    q=mod['cylindrical'][now['camera']]
    assert q['projection']=='CENTRAL_CYLINDRICAL'and q['degrees']==cfg['degrees']
 changed=mod['operations']['linen741']['jars']
 assert len(changed['centres'])==7 and set(changed['retired'])==set(mod['geometry']['retired'])
 assert len(changed['retired'])==10 and len(art['assignment'])==len(old['assignment'])-4
 return a
if __name__=='__main__':
 import sys
 for k in ('yuhang','yuhang_after'):
  print(k,inspect(B/sys.argv[1],k)['project'])
