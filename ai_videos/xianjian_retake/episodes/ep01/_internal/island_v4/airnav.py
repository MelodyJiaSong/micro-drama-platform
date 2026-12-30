from airmedia import *
def write(f,q,prior):
 p=f.with_suffix('.next_breeze');wr(p,q);assert sha(f)==prior,f;p.replace(f)
def feature():
 nav=A/'_internal/review_navigation.json';h=sha(nav);o=rd(nav)
 if not(W/'oldnav.json').exists():shutil.copy2(nav,W/'oldnav.json')
 for k,id,t,folder in [('scenePreviews','s32-s33','林战 · 旋风与双藤 · 38.75 秒',ash),('scenePreviews','s38-s43','桃花泉初遇 · LY45 有声分镜',meet),('scenePreviews','s23-s43','第 3 集 · 仙灵岛 · 风咒与初遇 LY45',whole)]:
  if not(folder/'preview.json').exists():continue
  row=dict(id=id,title=t,path=rel(folder),part='ep03')
  v=[s for s in o[k] if s.get('id')!=id and s.get('path')!=rel(folder)]
  n=next((j for j,b in enumerate(v)if b.get('part')=='ep03'),0)
  if id!="s23-s43":n=next((j+1 for j,b in enumerate(v)if b.get("id")=="s23-s43"),n)
  v.insert(n,row);o[k]=v
 if o!=rd(nav):write(nav,o,h)
 for folder,adapt,label in [(lit,ash,'看新版林战'),(game,meet,'看新版初遇'),(P/'ep03_forest_blade',ash,'看新版白模'),(P/'ep03_island_full',whole,'看新版整集'),(P/'first_meeting_zl75',meet,'看新版初遇'),(P/'foe_leafspirit',ash,'看旋风白模')]:
  f=folder/'preview.json'
  if not f.exists() or not(adapt/'preview.json').exists():continue
  q=rd(f);h=sha(f);new=[dict(label=label,href=url(adapt))]
  if folder in [game,lit] and (whole/'preview.json').exists():new.append(dict(label='看新版整集',href=url(whole)))
  q['navigation']=new+[it for it in q.get('navigation',[])if it['href']not in [a['href']for a in new]]
  if rd(f)!=q:write(f,q,h)
 if not(whole/'preview.json').exists():
  f=ash/'preview.json';q=rd(f);h=sha(f)
  q['navigation']=[x for x in q['navigation']if x['href']!=url(whole)]
  if rd(f)!=q:write(f,q,h)
 else:
  f=ash/'preview.json';q=rd(f);h=sha(f)
  q['navigation']=[dict(label='整集预览',href=url(whole))]+[x for x in q['navigation']if x['href']!=url(whole)]
  if rd(f)!=q:write(f,q,h)
 print([s['title']for k in ['sceneCuts','scenePreviews']for s in rd(nav)[k]if s.get('id') in ['s32-s33','s38-s43','s23-s43']])
if __name__=='__main__':feature()
