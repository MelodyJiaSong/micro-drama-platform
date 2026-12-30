from compare50 import *
L=Path.cwd();A=B.parents[2]
def scope():
 f=T/'v2/acceptance.json';a=J(f)
 rec=dict(source=doc(f),title=a['protocol'],version=a['version'],site=a['site'],tables={})
 for key,v in a['tables'].items():
  group=v['instance'];card=v['card'];project=a['projects'][group]
  layout=J(Path(project['layout']['path']))[card];views=J(Path(v['cameras']['path']))
  assert set(v['poses'])==set(layout['views']) and v['anchors']==layout['anchors']
  assert len(v['poses'])==len(v['photos'])==5
  assert sha(Path(v['cameras']['path']))==v['cameras']['sha256']
  for angle,spec in v['poses'].items():
   assert spec['camera']==views[angle]['camera']
   assert math.dist(spec['eye'],views[angle]['eye'])<.002 and math.dist(spec['target'],views[angle]['target'])<.002
   assert spec['camera']==layout['views'][angle]['camera']
   assert math.dist(spec['eye'],layout['views'][angle]['eye'])<.002
  rules=[{n:q[n]for n in ('id','name','weight','criterion','dependsOn','retest')}for q in v['dimensions']if q['id']in (2,6)]
  assert len(rules)==2
  rec['tables'][key]=dict(source={x:project[x]for x in ('project','layout')},camera=v['cameras'],criteria=rules,angles=v['poses'],photos=v['photos'],anchors=len(v['anchors']))
 assert len(rec['tables'])==13
 print('Evidence snapshot',rec['source'],len(rec['tables']),flush=True)
 save('scope50.json',rec)
def registry():
 out={}
 for n in ['environment_spaces','asset_registry','environment_surveys']:
  f=A/'_internal'/(n+'.json')
  reg=J(f);extract={}
  if n=='environment_spaces':
   extract=dict(units=reg['units'],nodes={k:v for k,v in reg['nodes'].items()if k.startswith('yuhang')},passages=[t for t in reg['passages']if str(t.get('start','')).startswith('yuhang')])
  elif n=='environment_surveys':
   extract={k:dict(hash=v['hash'],note=v['note'])for k,v in reg.items()if k.startswith('yuhang')}
  else:
   extract={'buildings':{k:list(v.keys())for k,v in reg['buildings'].items()if k.startswith('yuhang')},'environments':{k:list(v.keys())for k,v in reg['environments'].items()if k in J(T/'selection.json')}}
  print(n,str(extract)[:180]);out[n]=dict(source=doc(f),site=extract)
 save('registryCheck50.json',out)
if __name__=='__main__':scope();registry()

