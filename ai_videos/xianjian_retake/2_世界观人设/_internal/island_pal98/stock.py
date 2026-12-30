"""环境定装清单。只读取作品和原始审计，逐层回溯改稿。"""
from photo import *
from collections import OrderedDict,Counter
from functools import lru_cache
from lenses import owner as optics
import re,os
directions=['front','reverse','side','wide','plan']
labels=dict(zip(directions,ar.VIEWS))
region=['shuiyue','lotus','island','maze','mercy','tomb']
extra={'shuiyue_cut':('shuiyue',['clearwell']),'shuiyue_wedding':('shuiyue',['vow']),'shuiyue_after':('shuiyue',['palace','stonegate','hallway']),'island_robe':('island',['willow']),'tomb_after':('tomb',['tomb']),'maze_six':('maze',['mazepost','guardianward']),'maze_open':('maze',['mazepost','lotusmaze'])}
def official(inst):return extra[inst][0]if inst in extra else inst
def members(inst):
 return list(reg['buildings'][inst]['cameras'])if inst in region else extra[inst][1]
def key_of(inst,card):
 if inst in region:return card
 return dict(shuiyue_cut='cut_',shuiyue_wedding='wedding_',shuiyue_after='after_',tomb_after='funeral_',maze_six='six_',maze_open='risen_',island_robe='robe_')[inst]+card
def prepare():
 p=root/'picks.json'
 if p.exists():return
 data={}
 for inst in region+list(extra):
  for k in members(inst):data[key_of(inst,k)]=[1]*5
 data.update(stonegate=[2,3,2,3,2],palace=[3,5,5,5,4],hallway=[2,2,1,1,1],clearwell=[2,1,2,2,1],pill=[2,1,1,1,1],vow=[1,2,2,1,1],courtyard=[4,1,1,1,1],lotuslake=[3,1,1,1,1],guardianward=[2,1,1,1,1],mazepost=[2,1,1,1,1])
 dump(p,data)
prepare()
picks=json.loads((root/'picks.json').read_bytes())
if os.getenv('ISLAND_PROOF_EDITION'):
 proof=os.environ['ISLAND_PROOF_EDITION']
 assert re.fullmatch(r'[a-z0-9_]+',proof)
 edits=json.loads((root/'reconciliation'/'editions'/(proof+'.json')).read_bytes())
 assert set(edits)<=set(picks) and all(len(v)==5 and all(isinstance(i,int) and 0<i<100 for i in v)for v in edits.values())
 picks.update(edits)
keys={key_of(k,z):(k,z)for k in region+list(extra)for z in members(k)}
def file(name,direction,edition=None):
 edition=edition or picks[name][directions.index(direction)]
 return root/'photos'/('hd%02d'%edition)/name/(direction+'.png')
def reel(inst):
 for card in members(inst):
  name=key_of(inst,card)
  for d in directions:yield card,d,file(name,d)
@lru_cache(maxsize=1)
def events():
 f=file('stonegate','front');p=RequestLog(f).path
 records=ar.photo_events(p)
 return {Path(e['request']['target']).resolve():(rid,e)for rid,e in records.items()if 'request'in e and 'result'in e and e['request'].get('target')and 'island_pal98'in e['request']['target']}
def link(a):return {k:a[k]for k in ('id','version','sha256')}
def ref_table():
 return dict()
def native(p,store):
 p=p.resolve()
 if p in store:return link(store[p])
 assert p.is_relative_to(root/'photos'),str(p)
 cod=p.parent.name;inst,card=keys[cod];way=p.stem
 f=events()
 if p not in f:raise ValueError(('实际回执未匹配',p))
 rid,e=f[p]
 original=e['request']['request'];refs=[]
 for item in original['references']:
  path=Path(item['path']).resolve()
  assert sha(path)==item['sha256']and path.stat().st_size==item['bytes']
  refs.append(path)
 sig=sha(p)
 with Image.open(p)as img:
  width,height=img.size
  assert img.format=='PNG'and width>=1280 and height>=720 and width>height and abs(width/height-16/9)<.053
  img.verify()
 ar.check_photo_receipt(p,way,sig,rid,width,height,[sha(q)for q in refs])
 info=dict(provider='codex_imagegen',operation='image_gen',requestId=rid,instance=inst,view=labels[way],width=width,height=height)
 sources=[native(q,store)for q in refs]
 if inst in extra:
  assert refs and refs[0]==file(card,way),(inst,card,way,'变景源不一致')
  info['stateSource']=sources[0]
 # An edited parent or a new state master starts a separate audited branch.
 # Follow the actual receipt chain, not the oldest file in the folder.
 local=[store[q]for q in refs if q.parent.name==cod]
 if not local:
  assert way=='front',(p,'分支缺正向源')
  if inst not in extra and card in optics:
   assert refs==[file(optics[card],'front')],(card,refs,'分机位来源曾切换')
   info['cameraSource']=sources[0]
  elif inst in extra:assert refs==[file(card,'front')],(card,refs)
  elif inst not in extra:assert not sources,(card,refs,'母图有来源')
 else:
  bases=[r['photo'].get('basis')or link(r)for r in local]
  assert all(r==bases[0]for r in bases),(p,'混入不同定装支系')
  info['basis']=bases[0]
 label=reg['environments'][card]['title']+' · '+labels[way]
 if inst in extra:label+=' · '+inst
 store[p]=dict(id='xl98_'+cod+'_'+way+'_'+sig[:12],version=p.parent.parent.name,sha256=sig,category='背景',subject=card,title=label,kind='image',slot='alternate',status='candidate',path=p.relative_to(Path.cwd()).as_posix(),sources=sources,photo=info)
 return link(store[p])
def stock(instances):
 store=OrderedDict();used=set();seen=set();group={};errors=[]
 for inst in instances:
  group[inst]={}
  for card,d,p in reel(inst):
   row=group[inst].setdefault(card,{})
   if not p.exists():row[labels[d]]=None;continue
   try:
    ref=native(p,store)
    assert ref['sha256']not in used
    used.add(ref['sha256']);row[labels[d]]=ref
    tag=store[p]['photo']['requestId']
    assert tag not in seen
    seen.add(tag)
   except Exception as exc:
    errors.append((p.relative_to(root).as_posix(),str(exc)[:445]))
    row[labels[d]]=None
  print(inst,sum(bool(i)for row in group[inst].values()for i in row.values()),'/',len(members(inst))*5,flush=True)
 print('回执',len(store),'选用',len(used),'异常',len(errors),flush=True)
 for a in errors:print(*a,flush=True)
 return dict(assets=list(store.values()),byInstance=group,errors=errors)
if __name__=='__main__':
 data=stock(region+list(extra))
 dump(root/'stock.json',data)
