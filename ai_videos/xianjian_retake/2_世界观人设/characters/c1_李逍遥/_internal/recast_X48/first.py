from inventory import *
s=read(ep/'audio_preview.json')
pics=read(ward/'inventory.json')
items=[]
known={r['src'] for r in pics}
for q in s['items']:
 for frame in q.get('frames',[]):
  p=frame.get('original')
  if not p or p in known:continue
  known.add(p)
  items.append(dict(key='f'+str(600+len(items)),sid=int(q['chapter'][1:]),code=600+len(items),src=p,cast=[],beat=q['title'],action=q.get('note','')))
for i,k in enumerate(('look','escape','rise','skid')):
 p=ep/'_internal/scene1_review_v4/art'/(k+'.png')
 items.append(dict(key='v4_'+k,sid=1,code=900+i,src=rel(p),cast=[],beat=k,action=k))
print(len(items),collections.Counter(i['sid'] for i in items))
save(ward/'extra.json',items)
sheet(items,'first')

