from units import *
import cv2,numpy as np,shutil,copy,re
cv2.setNumThreads(2)
legacy=read(E/'previews/ep03_lotus_take115/preview.json')
def bind(all_slots,items):
 pool={g['id']:g for v in (legacy,doc) for g in v['seedance']['groups']};used={}
 edits=read(W/'labels.json')if (W/'labels.json').exists()else {}
 for idx,z in enumerate(all_slots):
  k=z['k'];row=plan['edit'][int(k[1:])-1]
  src=z['srcKey']
  item=items[idx]
  if k in edits:item.update(edits[k])
  item['badge']=src+' · Seedance '+('原拍' if z['old'] else '本批回片')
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
 u=E/('previews/ep03_lotus_take128'+suffix);loc=u/'_internal'/short
 loc.mkdir(parents=True,exist_ok=True)
 v=u/('film_'+short+'.mp4')
 if not v.exists():shutil.copyfile(root/'cut.mp4',v)
 assert sha(v)==dg
 items=[];chapters={}
 cap=cv2.VideoCapture(str(v));current=0
 cuts={}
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
  if z['old']:
   src=legacy['items'][z['old']-1]
   assert src['chapter']==r['chapter']and src['shot']==r['shot']
   if n not in [64,66,67,69,70,71]:
    r.update(detail=src['detail'],title=src['title'])
  if n==45 and z['old']:
   r['title']='S36 · st12 · 离开观音台'
   r['detail']='他放下破天锤，乘褐叶驶向远处另一座石台。'
  change={
    15:('留意台边','铜褐叶贴在石台边。'),
    23:('第一尊','他走近石武士，抬眼望向石像。'),
    24:('取出破天锤','取锤时，想起破阵须敲碎六具石像。'),
    25:('试准落点','锤首贴近石像腿甲。'),
    28:('柱脚的莲蓬','雾散开，石柱上长着一朵莲蓬。'),
    29:('取一颗','他从莲蓬里捻出一颗白色的种子。'),
    31:('婶婶，等我回来','他把雪莲子收进包中，轻声说「婶婶，等我回来。」'),
    40:('水中倒影','石像的倒影映在水上。'),
    42:('停住','锤子在白石衣褶前停下。'),
    43:('认出观音','镜头抬起，露出观音像。'),
    44:('可不能砸','他收住手，放下锤子。'),
    48:('寻找落脚处','他停在堤边，望向水面。'),
    49:('两叶之间','俯看两片铜褐叶之间的青叶。'),
    55:('脚边碎石','第五尊化为碎石。'),
    56:('查看破天锤','逍遥低下头，查看手中的锤子。'),
    57:('只剩最后一尊了','他检查锤身，望向隔水的最后一尊。'),
    61:('雾后石像','循着水路，最后一尊石武士就在前方。'),
    63:('举锤','他攥紧锤柄，双手把锤举过头顶。'),
    64:('破天锤崩碎','击中石甲时，锤头和锤柄一同崩碎。原拍画面加碎片合成。'),
    65:('石像倒塌','石武士裂开，碎块砸入水中。借用本批 M027 末段倒塌素材，裁切反向后接在最后一次击锤上。'),
    66:('水面重归平静','手中空了，眼前仍是水。'),
    67:('寻找出路','他随褐叶穿过水面，四处寻找出路。'),
    69:('一格白光','隔水看去，四格中只有最远那一块反复闪着白光。白光为后期合成。'),
    70:('登台','他从褐叶踏上八角台。'),
    71:('踏上白光','靴底压下，白光熄灭，金色十字沿砖缝亮起。'),
    78:('仙灵洞天','他俯身看清苔石上的四个字，轻声念出「仙灵洞天？」'),
    79:('一声水响','水声从桃林里传来，他停下来听。')
  }
  if n in change:
   label,r['detail']=change[n];r['title']=r['title'].rsplit('·',1)[0]+'· '+label
  r.update(t=start,end=end,image=p.as_posix(),note=r['detail'])
  items.append(r)
  if z['old']:tl.append(z['k'])
  else:raw.append(z['k'])
 cap.release()
 gs=bind(ss,items)
 chapters['s36']['title']='S36 · 认出观音与再破两尊'
 chapters['s37']['title']='S37 · 最后一锤与一格白光'
 groups=dict(model='Seedance 2.5',format='16:9 · 720p',groups=gs,cutSha256=dg)
 d=dict(version=3,part='ep03',lang='zh',title=title,tagline=f'Seedance 2.5 · 720p · {len(ss)} 镜 · 新旧原片混剪，未锁片',duration=cut['seconds'],editVersion=short,sha256=dg,chapters=list(chapters.values()),items=items,video=v.as_posix(),seedance=groups,navigation=[dict(label='对照拍摄前预演',href='/episode-preview?path='+P.as_posix()+'&v='+doc['editVersion'])],notes=[dict(title='实际剪辑来源',items=[f'{len(raw)} 镜采用这次新拍的画面，{len(tl)} 镜取自此前的 Seedance 原拍。未混入预演。','可切换到各镜原始拍摄资料。同一组的完整提示词包括未剪入的动作。','选用原拍的镜号为 '+'、'.join(tl)+'。'])])
 if extra:
  d['notes'][0]['items'].append('第 18 镜把此前拍过的穿柱、回头两段画面接在一起，继续用本次新拍的“我没动啊”。第 21 镜用原拍俯视，水声取自本次新拍。')
  d['notes'].append(dict(title='本段范围',items=['从出林到第一次乘叶抵岸，停在第一道石堤。后续石像、石砖与桃林尚未剪入。']))
 d['notes']=[dict(title='本次剪辑',items=[f'从出林到仙灵洞天，共 {len(ss)} 段。{len(raw)} 段取自本批，另 {len(tl)} 段取自前版原拍。没有插入故事板或白模。','M054 起的新片尚未收齐。开箱取五张灵符暂缺，旧版的拾符和观音台闪回已去掉。','最后一锤的碎片和单格白光采用后期合成，最后一尊倒下借用了 M027 的尾段。','资料模式展示各段所用原片的完整拍摄指令与原件。未采用的原拍内容可能仍出现在提示词内。'])] 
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
 before='ep03_lotus_take126_opening';i=s.index(before,s.index('"'+key+'"'))
 pos=list(re.finditer(r'^    \{\r?$',s[:i],flags=re.M))[-1].start()
 ins='    '+json.dumps(row,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
 s=s[:pos]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[pos:]
 curr=json.loads(s)[key];assert [x for x in curr if x!=row]==prior and curr[curr.index(row)+1]['path'].endswith(before)
 assert path.read_bytes()==source
 (W/name/'navbefore.json').write_bytes(source)
 p=path.with_suffix('.part128');p.write_bytes(s.encode());assert path.read_bytes()==source;p.replace(path);print('nav',curr.index(row),id)
if __name__=='__main__':
 if sys.argv[1]=='nav':nav(*sys.argv[2:])
 else:display(*sys.argv[1:])
