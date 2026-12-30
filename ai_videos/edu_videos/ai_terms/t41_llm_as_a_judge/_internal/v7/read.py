import json,glob
for f in glob.glob("sub*.json3"):
 print(f)
 last=-1
 for e in json.load(open(f,encoding='utf8'))['events']:
  s=''.join(x.get('utf8','') for x in e.get('segs',[])).strip()
  if not s:continue
  t=e['tStartMs']//1000
  if t//20!=last:print('\n',t,end=' ');last=t//20
  print(s,end=' ')
 print()
