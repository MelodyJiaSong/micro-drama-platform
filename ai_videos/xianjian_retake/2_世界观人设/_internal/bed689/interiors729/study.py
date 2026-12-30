from pathlib import Path
import json,re,collections,hashlib,math
o=Path(__file__).resolve().parent;b=o.parent;m=b/'m42'
def read(path):return json.loads(path.read_bytes())
def obj(v):return read(o/(v+'_observed.json'))
p=obj('m38_yuhang'); d=obj('m42_yuhang'); z=obj('m42_yuhang_after')
def center(r):return tuple(round((a+b)/2,3) for a,b in zip(*r[:2]))
def nm(k):return re.sub(r'\.\d+$','',k)
def size(r):return tuple(round(b-a,3)for a,b in zip(*r[:2]))
def group(obs=d,match='.',box=(-15,15,-14,7,-.3,7.5)):
 for n,r in obs.items():
  x,y,h=center(r);lo,hi,bot,top,fl,roof=box
  if lo<=x<=hi and bot<=y<=top and fl<=h<=roof and re.search(match,n):yield n,r
for ver,obs in [('m38',p),('m42',d),('after',z)]:
 t=read(o/('m42_yuhang_source.json'if ver=='m42' else 'm38_yuhang_source.json'if ver=='m38'else 'm42_yuhang_after_source.json'))
 print(ver,t['unit'], t['scale'],{room:sum(bool(item['aligned'])for item in anchors.values()) for room,anchors in t['anchors'].items()})
for v1,v2 in [(p,d),(d,z)]:
 lower=collections.Counter(nm(n)for n,r in group(v1)if v2.get(n)!=r)
 more=collections.Counter(nm(n)for n,r in group(v2)if v1.get(n)!=r)
 print('lost',lower.most_common(40),'gained',more.most_common(40))
for n,r in group(z,'陶盆|门下槛|木门槛|席茶杯|翻茶杯|泼茶|中席白壶|^座面|^桌面|栏杆盆|廊门帽|廊榄|^廊口|^面架框|^熟铜|^旧麻面|^挂灯'):
 print(n,center(r),size(r),r[3],r[4])
for key,box in [('lower',(-14.5,-8,-1.2,6.3,0,3.6)),('annex',(-8,-2,-1.2,6.3,0,3.6)),('bed',(5,12.6,-.6,6.1,3.6,7.3)),('kitchen',(-13,-5.8,-7.6,-1,0,3.45))]:
 print(key,dict(collections.Counter(nm(n)for n,r in group(d,'枕|被|面巾|屉|柜|架顶|格扇|格门|扇面|扉|门扇|眼灶|碗架|^锅|挂灯|茶杯|瓷杯|杯子|茶盏|白瓷壶|吊灯|灯芯|纸灯|球灯|灯罩|^格窗|铺面|壶身',box))))
print([p.name for p in (m/'checks729').glob('*.json')]);print([(p.name,len(list(p.glob('*.jpg'))))for p in (m/'inspection').glob('*')])
