from pathlib import Path
import sys,json,hashlib
x=Path(sys.argv[1]); dr=x.parents[2]; parent=x/'review'
a=parent/'clearwell02'; b=parent/'cutwell02'
def load(p):return json.loads(Path(p).read_bytes())
ca,cb=[load(x/f'kits/v2/{i}_clearwell.json') for i in ['shuiyue','shuiyue_cut']]
from tools.asset_registry import navigation_registry,verify_file,Registry,SpatialCatalog
from collections import Counter
from math import dist
index=navigation_registry(dr); byid={s.id:s for s in index.assets}
for d,k in [(a,ca),(b,cb)]:
 sc=load(d/'schema.json'); probes=load(d/'blender.json'); cast=load(d/'cast.json')
 vals={'instance':k['instance'],'digest':probes['sha'],'schema':{},'navigation':index.drama,'verified':{},'gates':cast['gates'],'cast':{},'walks':{},'cameras':{},'anchors':{},'shelf':{}}
 for model,name in [(Registry,'drama-assets'),(SpatialCatalog,'environment-spaces')]:
  raw=load(Path('tools/schemas')/(name+'.schema.json'));raw.pop('$schema',None)
  vals['schema'][name]=raw==model.model_json_schema()
 for cam,img in sc['photos'].items():
  item=byid[img['id']]
  try:
   verify_file(Path.cwd(),item)
   vals['verified'][cam]=dict(id=item.id,version=item.version,request=item.photo.requestId,hash=item.sha256,exact=True)
  except Exception as e: vals['verified'][cam]=dict(id=item.id,exact=False,detail=str(e))
 for label in ['水蓝','赭黄']:
  z=[s for n,s in cast['cast'].items() if label in str(s[2])]
  lo=[min(s[1][0][i] for s in z) for i in (0,1,2)];hi=[max(s[1][1][i] for s in z) for i in (0,1,2)]
  vals['cast'][label]=dict(count=len(z),lo=lo,hi=hi,height=round(hi[2]-lo[2],5))
 for n,(path,count,hits,levels) in probes['walking'].items():
  vals['walks'][n]=dict(path=path,count=count,hits=hits,elevations=[min(levels),max(levels)],step=round(max(abs(u-v) for u,v in zip(levels,levels[1:])),6))
 l=load(k['layout']['path'])
 for s in k['cameras']:
  for n,r in l[s]['views'].items():
   v=probes['cameras'][r['camera']]
   vals['cameras'][r['camera']]=dict(error=round(dist(v[0],r['eye']),7),dir=v[5],sensor=v[3],lens=v[2],lens_error=round(abs(v[2]-r['lens']),6),eye=v[0],occlusion=v[7])
 for n,(name,x0,y0,z0) in l['clearwell']['anchors'].items():
  v=probes['anchors'][n];vals['anchors'][n]=[name,v[0]==name,round(dist(v[1],(x0,y0,z0)),7)]
 if d==b:
  bottles={n:q for n,q in probes['reach'].items() if '药瓶' in n}
  target=bottles['白玉药瓶.044']; lift=[s for n,s in probes['objectsLocal'].items() if '塞' in n and 4.76<s[0][0][0]<4.93 and s[0][0][1]>31.9]
  vals['shelf']=dict(count=len(bottles),height_rows=Counter(v[0][0][2] for v in bottles.values()),target=target,cap=lift[0],space=round(1.746-lift[0][0][1][2],5),depth=round(target[2][1][1]-31.69,5),lower_hits=sum(q[2][0]==n for n,q in bottles.items() if q[0][0][2]<1.55))
 print(d.name,'verified',sum(z['exact'] for z in vals['verified'].values()),'issues',[z for z in vals['verified'].values() if not z['exact']][:2],vals['cast'],vals['shelf'],[(n,z['step']) for n,z in vals['walks'].items()])
 (d/'qa.json').write_text(json.dumps(vals,ensure_ascii=False,indent=1),encoding='utf8')

