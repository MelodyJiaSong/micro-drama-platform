from publish import *
imgs,orig=maps()
def translate(data):
 if isinstance(data,list):
  for q in data:translate(q)
 elif isinstance(data,dict):
  for key in ('path','image'):
   s=data.get(key)
   if isinstance(s,str)and s in orig:
    path=get(orig[s]);data[key]=rel(path)
    if 'mtime'in data:data['mtime']=stamp(path)
  for q in data.values():translate(q)
def initial(f):
 b=w/'before'/f.relative_to(d)
 return read(b if b.exists() else f)
def others():
 nd=read(nav)
 mf=[ep/'audio_preview.json']+[Path(r['path']).resolve()/'audio_preview.json'for r in nd['scenePreviews']if r['id']=='s1-s47'or r['id']in ['s'+str(j)for j in range(40,48)]]
 results={}
 for f in mf:
  m=initial(f);old=read(f)
  changed=update(m)
  if not changed:continue
  assert old['audio']==m['audio']and old['cues']==m['cues']
  m['eyebrow']=m['eyebrow'].split(' · ZL60')[0]+' · ZL60'
  if not any('id=c34'in s['href']for s in m.get('navigation',[])):m.setdefault('navigation',[]).append(dict(label='赵灵儿 ZL60 · 人物卡',href='/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c34'))
  commit(f,m);results[rel(f)]=changed
  print(f.parent.name,len(changed))
 save(w/'other.json',results)
 s=ep/'storyboard/storyboard.json';old=initial(s);translate(old)
 for r in old['scenes']:
  for h in r['shots']:
   v=h.get('image',{});name=r['id']+'/'+h['id']
   if isinstance(v,dict)and v.get('path','').startswith(rel(w/'frames')+'/'):
    nd['frameThumbs'][name]=dict(path=v['path'],mtime=v['mtime'])
 commit(s,old);commit(nav,nd)
 obj=read(cc);translate(obj)
 card=next(t for gr in obj['groups']for t in gr['cards'] if t['id']=='c34')
 for shot in card['shots']:
  key=shot['scene']+'_'+shot['shot']
  ids=[k for k in chosen if rows[k]['tag']==key]
  if ids:shot['image']=rel(get(ids[0]))
 card['studies']['groups']=[v for v in card['studies']['groups']if v['label']in ['四种表情','全身定妆']]+[dict(label='仙灵岛',pictures=[ref(get(i),name)for i,name in [(433,'雷下初见'),(443,'门边回望'),(456,'报上名字'),(460,'一言为定')]]),dict(label='既不回头',pictures=[ref(get(i),name)for i,name in [(485,'替他求情'),(522,'欲言又止'),(537,'听见承诺'),(544,'门前送别')]])]
 commit(cc,obj)
 assert all(f'ZL10'not in q['label'] for q in card['images'])
 print('linked shots',sum('/lock60/'in t['image']for t in card['shots']))
if __name__=='__main__':others()
