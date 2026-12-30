from units import *
import cv2,numpy as np,shutil,copy,re
cv2.setNumThreads(2)
legacy=read(E/'previews/ep03_lotus_take115/preview.json')
def bind(all_slots,items):
 pool={g['id']:g for v in (legacy,doc) for g in v['seedance']['groups']};used={}
 edits=read(W/'labels.json')if (W/'labels.json').exists()else {}
 for idx,z in enumerate(all_slots):
  k=z['k'];row=plan['edit'][int(k[1:])-1]
  src=Path(row['original']).parent.name if k in cache else z['srcKey']
  item=items[idx]
  if k in edits:item.update(edits[k])
  item['badge']=src+' · Seedance '+('原拍' if src!=k else '新拍')
  used.setdefault(src,[]).append(idx)
 groups=[]
 for src,ids in used.items():
  g=copy.deepcopy(pool[src]);fg=g['shots']
  original=Path(g['promptPath']).read_text('utf8')
  assert sha(g['promptPath'])==g['promptSha256']
  assert all(sha(inp['path'])==inp['sha256'] for inp in g['inputs'])
  assert original=='\n'.join([g['prefix']]+[v['text']for v in fg]+[g['suffix']]),src
  assert len(ids)<=len(fg)
  def choose(pos,idx):
   v=items[idx];matches=[j for j,sh in enumerate(fg) if sh.get('staging',{}).get('key')==v['key']]
   if not matches and src.startswith('S'):
    matches=[j for j,sh in enumerate(fg) if legacy['items'][sh['item']-1]['chapter']==v['chapter']and legacy['items'][sh['item']-1]['shot']==v['shot']]
   return matches[0] if matches else pos
  ix=[choose(pos,idx)for pos,idx in enumerate(ids)]
  if sorted(set(ix))!=ix:ix=list(range(len(ids)))
  shots=[]
  for pos,idx in enumerate(ids):
   shot=copy.deepcopy(fg[ix[pos]]);shot.update(item=idx+1)
   shot.pop('referenceTime',None)
   a=ix[pos] if pos else 0;b=ix[pos+1] if pos<len(ids)-1 else len(fg)
   shot['text']='\n'.join(sh['text']for sh in fg[a:b])
   shots.append(shot)
  g['shots']=shots
  assert original=='\n'.join([g['prefix']]+[v['text']for v in shots]+[g['suffix']])
  groups.append(g)
 return groups
def display(name,suffix,title):
 root=W/name;cut=read(root/'cut.json');dg=cut['sha'];short=dg[:12];ss=copy.deepcopy(cut['slots'])
 extra=next((z for z in ss if z['k']=='M018p'),None)
 if extra:
  follow=ss[ss.index(extra)+1]
  assert follow['k']=='M018' and follow['srcKey']==extra['srcKey']
  follow['frame']=extra['frame'];ss.remove(extra)
 assert sha(root/'cut.mp4')==dg
 if any(z['k']=='M003p'for z in ss):
  forest=next(z for z in ss if z['k']=='M003p')
  follow=ss[ss.index(forest)+1]
  assert follow['k']=='M003' and follow['srcKey']==forest['srcKey']
  follow['frame']=forest['frame'];ss.remove(forest)
 u=E/('previews/ep03_lotus_take126'+suffix);loc=u/'_internal'/short
 loc.mkdir(parents=True,exist_ok=True)
 v=u/('film_'+short+'.mp4')
 if not v.exists():shutil.copyfile(root/'cut.mp4',v)
 assert sha(v)==dg
 items=[];chapters={}
 cap=cv2.VideoCapture(str(v));current=0
 cuts=read(W/'alternates.json')
 tl=[];raw=[]
 for idx,z in enumerate(ss):
  n=int(z['k'][1:]);old=doc['items'][n-1];key=old['chapter']
  start=z['frame']/24;end=z['next']/24
  if key not in chapters:chapters[key]=dict(next(x for x in doc['chapters'] if x['id']==key),t=start)
  p=loc/f'still{idx+1:03}.jpg'
  m=(z['frame']+z['next'])//2
  while current<m:assert cap.grab();current+=1
  ok,img=cap.read();assert ok;current+=1
  assert cv2.imwrite(str(p),img,[cv2.IMWRITE_JPEG_QUALITY,91])
  r={j:old[j] for j in ['chapter','shot','key','title','detail','subtitle','referenceUse']}
  r.update(t=start,end=end,image=p.as_posix(),note=old['detail'])
  items.append(r)
  if z['k'] in cache or z['k'] in cuts:tl.append(z['k'])
  else:raw.append(z['k'])
 cap.release()
 gs=bind(ss,items)
 groups=dict(model='Seedance 2.5',format='16:9 · 720p',groups=gs,cutSha256=dg)
 d=dict(version=3,part='ep03',lang='zh',title=title,tagline=f'Seedance 2.5 · 720p · {len(ss)} 镜 · 审看剪辑，未锁片',duration=cut['seconds'],editVersion=short,sha256=dg,chapters=list(chapters.values()),items=items,video=v.as_posix(),seedance=groups,navigation=[dict(label='对照拍摄前预演',href='/episode-preview?path='+P.as_posix()+'&v='+doc['editVersion'])],notes=[dict(title='实际剪辑来源',items=[f'{len(raw)} 镜采用这次新拍的画面，{len(tl)} 镜取自此前的 Seedance 原拍。未混入预演。','可切换到各镜原始拍摄资料。同一组的完整提示词包括未剪入的动作。','选用原拍的镜号为 '+'、'.join(tl)+'。'])])
 if extra:
  d['notes'][0]['items'].append('第 18 镜把此前拍过的穿柱、回头两段画面接在一起，继续用本次新拍的“我没动啊”。第 21 镜用原拍俯视，水声取自本次新拍。')
  d['notes'].append(dict(title='本段范围',items=['从出林到第一次乘叶抵岸，停在第一道石堤。后续石像、石砖与桃林尚未剪入。']))
 write(u/'preview.json',d)
 info=dict(url='http://127.0.0.1:8766/episode-preview?path='+u.as_posix()+'&v='+short,path=u.as_posix(),sha=dg,count=len(items),groups=len(gs),new=raw,old=tl)
 write(root/'review.json',info);print(info['url'],len(gs),len(items))
def nav(name,title,id):
 o=read(W/name/'review.json');path=D/'2_世界观人设/_internal/review_navigation.json'
 source=path.read_bytes();s=source.decode('utf8')
 row=dict(id=id,part='ep03',title=title,path=o['path'])
 key='sceneCuts';prior=json.loads(s)[key]
 if row in prior:return
 assert not any(x['id']==id or x['path']==row['path']for x in prior)
 before='ep03_lotus_take115';i=s.index(before,s.index('"'+key+'"'))
 pos=list(re.finditer(r'^    \{\r?$',s[:i],flags=re.M))[-1].start()
 ins='    '+json.dumps(row,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
 s=s[:pos]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[pos:]
 curr=json.loads(s)[key];assert [x for x in curr if x!=row]==prior and curr[curr.index(row)+1]['path'].endswith(before)
 assert path.read_bytes()==source
 (W/name/'navbefore.json').write_bytes(source)
 p=path.with_suffix('.part126');p.write_bytes(s.encode());assert path.read_bytes()==source;p.replace(path);print('nav',curr.index(row),id)
if __name__=='__main__':
 if sys.argv[1]=='nav':nav(*sys.argv[2:])
 else:display(*sys.argv[1:])
