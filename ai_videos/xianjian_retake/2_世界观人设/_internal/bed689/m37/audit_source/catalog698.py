"""仅访问余杭客栈资产与所在的共享资产清册。发布前后逐块确认其他地点未变。"""
from pathlib import Path
import sys,json,hashlib,collections,os,copy
root=Path.cwd()
sys.path.insert(0,str(root))
R=Path(__file__).resolve().parent.relative_to(root)
art=R.parents[1];d=art.parent
def read(p):return json.loads(p.read_bytes())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,o):
 p.parent.mkdir(parents=True,exist_ok=True)
 t=p.with_name(p.name+'.inn-'+str(os.getpid()))
 with t.open('x',encoding='utf8',newline='\n')as fp:
  fp.write(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
 t.replace(p)
regpath=d/'_internal/asset_registry.json'
reg=read(regpath)
assets={a['id']:a for a in reg['assets']}
CARDS={'hall','loft','west','middle','bed','store','sickbed','kitchen','inn','lower','annex'}
STATES={'yuhang','yuhang_after'}
def unchanged(original,edited,keys):
 assert {k:v for k,v in original.items()if k not in keys}=={k:v for k,v in edited.items()if k not in keys}
def guard_registry(original,edited):
 unchanged(original,edited,{'assets','environments','buildings'})
 unchanged(original['environments'],edited['environments'],CARDS)
 unchanged(original['buildings'],edited['buildings'],STATES)
 a={q['id']:q for q in original['assets']};b={q['id']:q for q in edited['assets']}
 assert a.keys()<=b.keys() and len(b)==len(edited['assets'])
 for key,row in b.items():
  if a.get(key)==row:continue
  assert row['subject']in CARDS|STATES|{'yuhang.'+c for c in CARDS} and (key not in a or a[key]['subject']==row['subject']), (key,row['subject'])
def guard(files,treepath,surveyfile,bookfile):
 guard_registry(read(regpath),files[regpath])
 src=read(treepath);tree=files[treepath]
 unchanged(src,tree,{'nodes','passages'})
 allowed={'town','yuhang','main','f1','f2'}|{'yuhang.'+key for key in CARDS}
 unchanged(src['nodes'],tree['nodes'],allowed)
 def outside(t):return [p for p in t['passages']if p['start']not in allowed or p['end']not in allowed]
 assert outside(src)==outside(tree)
 unchanged(read(surveyfile),files[surveyfile],{k+'/'+c for k in STATES for c in CARDS})
 old=read(bookfile);fresh=files[bookfile]
 def outside_book(v):
  v=copy.deepcopy(v)
  for g in v['groups']:
   if g['id']=='sets':g['cards']=[x for x in g['cards'] if x['id'] not in CARDS]
  return v
 assert outside_book(old)==outside_book(fresh)

