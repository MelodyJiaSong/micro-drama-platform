from publish import *
from navigation import normalize
from tools import scene_board
mapping={'s40':{3:433,5:435,7:437,9:439,10:440,11:441},'s41':{2:443,4:445},'s43':{4:454,6:456,8:458,10:460,11:461},'s44':{3:468,5:474},'s45':{1:485},'s46':{3:509,5:513,9:522},'s47':{2:525,4:530,5:533,9:543}}
mapkey={(s,'st'+str(k)):i for s,v in mapping.items()for k,i in v.items()}
def flip():
 data=read(w/'b02.json')
 for k in [456,458,460,461]:
  f=get(k)
  ff('-i',w/'b02.png','-vf','crop='+':'.join(map(str,data['crops'][str(k)]))+',hflip','-frames:v',1,f)
 save(w/'direction.json',dict(horizontalFlip=[456,458,460,461],why='丹房以逍遥在左、灵儿在右为准。',derived='b02.png'))
def planning():
 shots=read(sb)['scenes']
 policy=read(ep/'_internal/reference_use.json')
 actual={}
 for key,k in mapkey.items():
  s,h=key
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
  info='\n\n本镜取第'+str(groups[idx].index(k)+1)+'格。'+('为衔接人物视线，整格水平翻转。'if idx==2 else '')+'仅供分镜审看。\n'
  put(pr,prtext+info)
  backup(refs);save(refs,[dict(path=rel(src),sha256=sha(src))])
  actual[s+'_'+h]=dict(frame=rel(frame),sha256=sha(frame),group=stem,k=k)
 save(w/'plan-index.json',actual)
 print('first frames',len(actual))
 for sc in scene_board.scenes(ep):
  s=sc['id']
  if s not in mapping:continue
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
    if k:=mapkey.get((sc['id'],h['id'])):
     h.update(image=dict(path=rel(get(k)),mtime=stamp(get(k))),reviewOnly=True)
  assert 'lock60/'not in str(b)
 updateobj(sb,boardfix)
 def navfix(n):
  normalize(n);translate(n)
  for r in n['scenePreviews']:r['path']=r['path'].replace('_arc_v5','_arc_v6')
  for sc in read(sb)['scenes']:
   for h in sc['shots']:
    v=h.get('image',{})
    if isinstance(v,dict)and 'lock75/'in v.get('path',''):
     n['frameThumbs'][sc['id']+'/'+h['id']]=dict(path=v['path'],mtime=stamp(root/v['path']))
  assert not any(q in str(n)for q in ['lock60/','ZL60'])
  assert sum(r['path'].endswith('_arc_v6')for r in n['scenePreviews'])==10
 updateobj(nav,navfix)
 def cardfix(b):
  translate(b);t=card(b);setcard(t,True)
  for q in t['shots']:
   k=mapkey[q['scene'],q['shot']]
   q['image']=rel(get(k))
  assert 'lock60/'not in str(b)and 'ZL60'not in str(t)
 updateobj(cc,cardfix)
 put(castweb,castweb.read_text(encoding='utf8').replace('_arc_v5','_arc_v6').replace('cast_v5.zip','cast_v6.zip'))
if __name__=='__main__':
 for k in sys.argv[1:]:dict(flip=flip,planning=planning,secondary=secondary,packs=packs)[k]()
