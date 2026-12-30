from crossing import *
from airnav import write
import urllib.parse
paths=[one,two,three]
labels=['三更之约','为婶求药','仙灵岛']
nr=lambda x:round(x*24)
def timecode(m):
 secs=int(m['duration']+.5)
 return f'{secs//60} 分 {secs%60} 秒'
def timeline(q,offset,only):
 out=[]
 for item in q['items']:
  t=nr(item['t']);e=nr(item['end'])
  if not only(t):continue
  label=copy.deepcopy(item)
  if q==b:e=min(e,L)
  label.update(t=(t+offset)/24,end=(e+offset)/24,badge=f'{(e-t)/24:.2f} 秒')
  if 'photoAt' in label:label['photoAt']+=offset/24
  if label['chapter']=='s31':
   st=label['shot']
   s={'st1':'小船破浪出海','st2':'浪花散开，船靠岸','st3':'谢过张四，赶进林中','st4':'雨声远去，走入密林'}[st]
   label.update(title=f'S31 · {st} · {s}',detail=s,note=s)
  if q==c:label['shot']=label['chapter']+'_'+label['shot']
  out.append(label)
 return out
def pictures(rows,d,h,film):
 path=d/'_internal'/h[:12];path.mkdir(exist_ok=True,parents=True)
 if d==three:
  for j,v in enumerate(rows):
   src=R/v['image'];target=path/('still%03d'%j+src.suffix)
   if not target.exists():shutil.copy2(src,target)
   assert sha(src)==sha(target)
   v['image']=rel(target)
  return
 points={nr(t['photoAt']) if 'photoAt'in t else (nr(t['t'])+nr(t['end']))//2:j for j,t in enumerate(rows)}
 assert len(points)==len(rows)
 expr=['eq(n\\,'+str(n)+')' for n in sorted(points)]
 while len(expr)>1:expr=['('+'+'.join(expr[i:i+3])+')' for i in range(0,len(expr),3)]
 run(['-threads',5,'-i',film,'-an','-vf','select='+expr[0]+',scale=480:270','-fps_mode','passthrough','-q:v',2,'-start_number',0,path/'still%03d.jpg'],Q)
 for j,n in enumerate(sorted(points)):
  assert j==points[n] and nr(rows[j]['t'])<=n<nr(rows[j]['end'])
  file=path/f'still{j:03d}.jpg'
  assert file.exists()
  rows[j]['image']=rel(file)
def validate(q,n):
 last=0
 assert len({(j['chapter'],j['shot'])for j in q['items']})==len(q['items'])
 for r in q['items']:
  assert nr(r['t'])==last and nr(r['end'])>last,r
  assert (R/r['image']).is_file()
  last=nr(r['end'])
 assert last==n==nr(q['duration'])
 assert [x['id']for x in q['chapters']]==list(dict.fromkeys(x['chapter']for x in q['items']))
 assert all(nr(t['t'])==next(nr(x['t'])for x in q['items']if x['chapter']==t['id'])for t in q['chapters'])
def follow(idx):
 return [dict(label=('上一集' if j<idx else '下一集')+' · '+labels[j],href=url(paths[j])) for j in (idx-1,idx+1) if 0<=j<len(paths)]
def compile_part(idx):
 is2=idx==2;d=paths[idx-1];f=Q/('0%d.mp4'%idx)
 n=N2 if is2 else N3
 ck=rd(Q/f'check{idx}.json');h=sha(f);assert ck['sha']==h and not ck['black'],ck
 if not is2:assert rd(Q/'landfall.json')['source']==c['sha256']
 title=f'第 {idx} 集 · '+labels[idx-1]
 rows=(timeline(b,0,lambda t:True)+timeline(c,L,lambda t:t<K)) if is2 else timeline(c,-K,lambda t:t>=K)
 pic=d/('screen_'+h[:12]+'.mp4')
 pictures(rows,d,h,f)
 if not pic.exists():shutil.copy2(f,pic)
 assert sha(pic)==h
 heads={x['id']:x['title'] for x in b['chapters']+c['chapters']}
 heads['s31']='S31 · 风浪中出海' if is2 else 'S31 · 风雨靠岸'
 chapters=[];seen=set()
 for row in rows:
  sc=row['chapter']
  if sc not in seen:
   seen.add(sc);chapters.append(dict(id=sc,title=heads[sc],t=row['t']))
 links=follow(idx-1)
 if is2:
  links.append(dict(label='分集前 · 市集篇',href=url(old2)))
  desc=['从市集回到客栈，听完洪大夫的诊断，逍遥决定出海救婶。','跨过客栈门槛时叠化到病榻，风浪接到下一集的岛岸。']
 else:
  links.extend([x for x in c.get('navigation',[]) if x['label'].startswith('实机')])
  links.append(dict(label='分集前 · 含求医段',href=url(old3)))
  desc=['从张四驾船靠岸开始，接林战、荷叶阵、桃花泉初遇和水月宫。','林战六句心声保留字幕，配音仍待返回。迷宫、泉边的心声使用字幕。']
 q=dict(version=2,lang='zh',part=f'ep0{idx}',title=title,duration=n/24,video=rel(pic),sha256=h,editVersion=h[:12],items=rows,chapters=chapters,navigation=links,notes=[dict(title='本集剪辑',items=desc)])
 q['tagline']=timecode(q)+f' · 720p · {len(chapters)} 场 · 正片精剪待审'
 validate(q,n)
 layers=([dict(source=b['sha256'],fromFrame=0,toFrame=5680,timeline=0),dict(source=c['sha256'],fromFrame=0,toFrame=K,timeline=L)] if is2 else [dict(source=c['sha256'],fromFrame=K,toFrame=17607,timeline=0)])
 rec=dict(sha=h,frames=n,sourceRanges=layers,frameRate=24,transitionFrames=H if is2 else 0,transitionOwner='s23' if is2 else None,recoveredFirstFrames=sha(T/'head/live_0.mp4')if is2 else None,verification=ck,shots=len(rows))
 save(d/'_internal/edit.json',rec)
 p=d/'preview.json'
 if p.exists():assert rd(p)['sha256']==h,p
 tmp=d/'_internal/ready.json';save(tmp,q);tmp.replace(p)
 print(idx,h[:12],n,timecode(q),len(rows),len(chapters),flush=True)
def link():
 f=one/'preview.json';ph=sha(f);q=rd(f)
 validate(q,8319)
 assert q['sha256']==rd(Q/'check1.json')['sha']
 if not(Q/'first-original.json').exists():shutil.copy2(f,Q/'first-original.json')
 ns=follow(0)
 q['part']='ep01'
 extra=[];files=[]
 for old in q.get('links',[]):
  if 'path'in old:files.append(old);continue
  oldurl=old['href']
  if oldurl.startswith('/episode-preview?'):extra.append(old)
  if oldurl.startswith('/api/media?path='):
   r=urllib.parse.unquote(oldurl.split('path=')[1])
   if (R/r).is_file():files.append(dict(label=old['label'],path=r))
 q['links']=files
 for x in extra+q.get('navigation',[]):
  if x['href']not in {z['href']for z in ns}:ns.append(x)
 q['navigation']=ns
 if rd(f)!=q:write(f,q,ph)
 nav=A/'_internal/review_navigation.json';prior=sha(nav);o=rd(nav)
 if not (Q/'navigation-prior.json').exists():shutil.copy2(nav,Q/'navigation-prior.json')
 first=[dict(id=id,part=f'ep0{j+1}',title=f'第 {j+1} 集 · {labels[j]} · 正片',path=rel(paths[j]))for j,id in enumerate(['s1-s6-v3','s7-s31','s31-s43'])]
 extras=[]
 for z in o['sceneCuts']:
  if z['path'] in [s['path']for s in first]:continue
  assert z['id']not in [s['id']for s in first]
  if z['path'] in (rel(old2),rel(old3)) and not z['title'].startswith('分集前'):z['title']='分集前 · '+z['title']
  extras.append(z)
 o['sceneCuts']=first+extras
 if rd(nav)!=o:write(nav,o,prior)
 assert rd(nav)['sceneCuts'][:3]==first
 for d in [lit,game,lotus,P/'ep04_lotus_path',old2,old3]:
  f=d/'preview.json';before=sha(f);q=rd(f)
  linkto=two if d==old2 else three
  target=dict(label='第二集正片 · 为婶求药'if linkto==two else'第三集正片 · 仙灵岛',href=url(linkto))
  q['navigation']=[target]+[x for x in q.get('navigation',[])if x['href']not in {url(linkto),url(old3)}]
  if rd(f)!=q:write(f,q,before)
 print('nav ready',flush=True)
if __name__=='__main__':
 checkin()
 validate(a,8319)
 compile_part(2);compile_part(3)
 rows=[r for d in [two,three] for r in rd(d/'preview.json')['items']]
 assert len(rows)==295 and len({(x['chapter'],x['shot'])for x in rows})==295
 assert [z['shot']for z in rows if z['chapter']=='s31']==[f's31_st{j}' for j in range(1,5)]
 link()

