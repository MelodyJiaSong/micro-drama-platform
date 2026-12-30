from publish import *

from tools import scene_board
mapping={'s40':{3:433,5:435,7:437,9:439,10:440,11:441},'s41':{2:443,4:445},'s43':{4:454,6:456,8:458,10:460,11:461},'s44':{3:468,5:474},'s45':{1:485},'s46':{3:509,5:513,9:522},'s47':{2:525,4:530,5:533,9:543}}
mapping['s44'][4]=469
mapping['s46'].update({4:510,7:517})
mapping['s47'].update({3:528,7:537,8:540,10:544})
mapkey={(s,'st'+str(k)):i for s,v in mapping.items()for k,i in v.items()}
def planning():
 shots=read(sb)['scenes']
 policy=read(ep/'_internal/reference_use.json')
 actual={}
 # The current shooting script has a longer spring sequence than the ten-episode review.
 for scene in shots:
  s=scene['id']
  if s not in {'s38','s39','s40','s41','s42','s43'}:continue
  for h in scene['shots']:
   key=h['id'];img=root/h['image']['path']
   assert 'ep03_spring_ly45' in rel(img) and img.exists()
   base=ep/'scenes'/s/'shots'/key/'planning'
   frame=base/(key+'_first_frame.png')
   assert rel(frame)not in policy['assets']
   if not frame.exists() and not(s=='s38' and key in ('st11','st12','st13')) and s not in ('s39','s40'):continue
   assert img.suffix=='.png'
   promote(img,frame)
   put(base/(key+'_first_frame_prompt.txt'),h['point']+'。'+h['action']+'\n取自桃花泉初遇 LY45 的同号分镜，供审看。原片位置见参考记录。\n')
   rf=base/'_internal/refs.json';backup(rf);save(rf,[dict(path=rel(img),sha256=sha(img))])
   actual[s+'_'+key]=dict(frame=rel(frame),sha256=sha(frame),source=rel(img))
 for key,k in mapkey.items():
  s,h=key
  if int(s[1:])<44:continue
  folder=ep/'scenes'/s/'shots'/h/'planning'
  frame=folder/(h+'_first_frame.png');pr=folder/(h+'_first_frame_prompt.txt')
  refs=folder/'_internal/refs.json'
  assert rel(frame) not in policy['assets']
  assert frame.exists() and get(k).exists()
  promote(get(k),frame)
  idx=next(j for j,g in enumerate(groups)if k in g)
  stem=f'b{idx:02}'
  if (w/(stem+'_r2.png')).exists():stem+='_r2'
  prtext=(w/(stem+'.txt')).read_text(encoding='utf8')
  origin=[src,w/'layout'/(f'b{idx:02}.png')]
  if (w/'tailored'/get(k).name).exists():
   from tailor import sets
   code='dress'+str(next(j for j,l in enumerate(sets)if k in l))
   origin=[sheet,w/'layout'/(code+'.png')]
   prtext=(w/(code+'.txt')).read_text(encoding='utf8')
  info='\n\n本镜取第'+str(groups[idx].index(k)+1)+'格。'+''+'仅供分镜审看。\n'
  put(pr,prtext+info)
  if (w/'tailored'/get(k).name).exists():
   put(pr,prtext+'\n\n本镜取第'+str(sets[int(code[5:])].index(k)+1)+'格。仅供分镜审看。');stem=code
  backup(refs);save(refs,[dict(path=rel(q),sha256=sha(q))for q in origin])
  actual[s+'_'+h]=dict(frame=rel(frame),sha256=sha(frame),group=stem,k=k)
 save(w/'plan-index.json',actual)
 print('first frames',len(actual))
 for sc in scene_board.scenes(ep):
  s=sc['id']
  if s not in mapping or int(s[1:])<44:continue
  folder=ep/'scenes'/s
  for f in (folder/'board').glob('*'):
   if f.is_file():backup(f)
  for g in sc.get('groups',[]):
   dest=folder/'groups'/g['id']/'board.png'
   tiles=w/'contact'/s/g['id'];tiles.mkdir(exist_ok=True,parents=True)
   for i,h in enumerate(g['shots']):
    f=folder/'shots'/h/'planning'/(h+'_first_frame.png')
    assert f.exists()
    ff('-i',f,'-vf','scale=640:360','-frames:v',1,tiles/f'{i:02}.png')
   cols,lines=scene_board.grid(len(g['shots']))
   ff('-i',tiles/'%02d.png','-vf',f'tile={cols}x{lines}','-frames:v',1,tiles/'board.png')
   promote(tiles/'board.png',dest)
  scene_board.build(ep,sc,True)
  assert not scene_board.stale(ep,sc)
  print(s,len(sc['shots']),flush=True)
def translate(obj):
 if isinstance(obj,list):
  for q in obj:translate(q)
 if not isinstance(obj,dict):return
 for key in ('image','path','original'):
  v=obj.get(key)
  if isinstance(v,str)and (i:=canonical(v)):
   obj[key]=rel(get(i))
   if 'mtime'in obj:obj['mtime']=stamp(get(i))
 for q in obj.values():translate(q)
def secondary():
 results={}
 for f in read(prev/'other.json'):
  mf=root/f
  m=read(mf);old0=copy.deepcopy(m)
  uses,refs=upgrade(m)
  assert m['audio']==old0['audio'] and m['cues']==old0['cues']
  commit(mf,m);results[f]=[a[-1]for a in uses];print(mf.parent.name,len(uses))
 save(w/'other.json',results)
 def boardfix(b):
  translate(b)
  for sc in b['scenes']:
   for h in sc['shots']:
    if int(sc['id'][1:])>=44 and (k:=mapkey.get((sc['id'],h['id']))):
     h.update(image=dict(path=rel(get(k)),mtime=stamp(get(k))),reviewOnly=True)
  assert 'lock60/'not in str(b)
 updateobj(sb,boardfix)
 def navfix(n):
  translate(n)
  for r in n['scenePreviews']:r['path']=r['path'].replace('_arc_v6','_arc_v7')
  for sc in read(sb)['scenes']:
   for h in sc['shots']:
    v=h.get('image',{})
    if isinstance(v,dict)and any(m in v.get('path','')for m in ('lockLY45/','ep03_spring_ly45/')):
     n['frameThumbs'][sc['id']+'/'+h['id']]=dict(path=v['path'],mtime=stamp(root/v['path']))
  assert not any(q in str(n)for q in ['lock60/','ZL60'])
  for v in n['sceneCuts']:
   if v['path'].endswith('/ep03_island_full'):
    v.update(path=rel(p/'ep03_island_ly45'),title='第 3 集 · 仙灵岛 · LY45 原时长版')
   elif v['path'].endswith('/ep03_island_cut'):
    v['title']='历史对照 · 第 3 集 · 仙灵岛 · 正片初剪'
  if any(v['path'].endswith('/ep03_breeze_ly45')for v in n['scenePreviews']):
   assert sum(r['path'].endswith('_arc_v7')for r in n['scenePreviews'])==9
  else:assert sum(r['path'].endswith('_arc_v7')for r in n['scenePreviews'])==10
 updateobj(nav,navfix)
 def cardfix(b):
  translate(b);t=card(b);setcard(t,True)
  t['shots']=[]
  for sc in read(sb)['scenes']:
   sid=sc['id']
   for j,h in enumerate(sc['shots'],1):
    include={'s38':j in (11,12,13),'s39':j in (2,4,6),'s40':j>=10,'s41':True,'s42':True,'s43':True}.get(sid,(sid,h['id'])in mapkey)
    if include:t['shots'].append(dict(scene=sid,shot=h['id'],title=h['id']+' · '+h['point'],image=h['image']['path']))
  assert 'lock60/'not in str(b)and 'ZL60'not in str(t)
 updateobj(cc,cardfix)
 put(castweb,article(castweb.read_text(encoding='utf8'),True))
if __name__=='__main__':
 for k in sys.argv[1:]:dict(planning=planning,secondary=secondary)[k]()
