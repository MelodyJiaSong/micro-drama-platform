"""只替换当前岛屿资产所在的 JSON 值。校验前未授权区逐字节保持原样，提交时检测并发写入。"""
import os, json, hashlib, re, tempfile,copy
from pathlib import Path
from audit import root,drama,ar,sha,dump
from tools import environment_review as er
from contextlib import ExitStack
def sig(raw):return hashlib.sha256(raw).hexdigest()
def ids(field,row):
 if field=='assets':return row['id']
 if field=='passages':return (tuple(sorted([row['start'],row['end']])),row['kind'])
 raise KeyError(field)
def patch(raw,original,new):
 text=raw.decode('utf8')
 assert json.loads(text)==original and original.keys()==new.keys()
 newline='\r\n'if '\r\n'in text else'\n'
 codec=json.JSONDecoder()
 edits=[]
 def fmt(obj,level):
  return json.dumps(obj,ensure_ascii=False,indent=2).replace('\n',newline+'  '*level)
 for field,value in original.items():
  if new[field]==value:continue
  assert field in ('buildings','environments','nodes','assets','passages')
  marker='\n  "'+field+'": '
  begin=text.index(marker)+len(marker)
  assert text.count(marker)==1 and text[begin]in '[{'
  def items(collection):
   if isinstance(collection,list):return {ids(field,row):row for row in collection}
   return collection
  a,b=items(value),items(new[field])
  assert len(a)==len(value)and len(b)==len(new[field])and list(b)[:len(a)]==list(a)
  changes={key for key in a if a[key]!=b[key]}
  p=begin+1;count=0
  while True:
   p+=len(text[p:])-len(text[p:].lstrip(' \r\n\t')) if count==0 else 0
   if text[p]in']}':break
   if type(value)is dict:
    key,p=codec.raw_decode(text,p)
    p=re.compile(r'\s*:\s*').match(text,p).end()
    row,end=codec.raw_decode(text,p)
   else:
    row,end=codec.raw_decode(text,p);key=ids(field,row)
   assert key in a and a[key]==row
   if key in changes:edits.append((p,end,fmt(b[key],2),field,key))
   count+=1
   pp=re.compile(r'\s*').match(text,end).end()
   if text[pp]in']}':p=end;break
   assert text[pp]==','
   p=re.compile(r'\s*').match(text,pp+1).end()
  assert count==len(a)
  additions=[]
  for key in list(b)[len(a):]:
   additions.append((fmt(key,0)+': ' if type(value)is dict else '')+fmt(b[key],2))
  if additions:
   suffix=''if a else newline+'  '
   sep=','+newline+'    '
   edits.append((p,p,(sep if a else newline+'    ')+sep.join(additions)+suffix,field,'+'+str(len(additions))))
 result=text
 for start,stop,insert,f,k in sorted(edits,reverse=True):result=result[:start]+insert+result[stop:]
 assert json.loads(result)==new
 return result.encode('utf8'),[[a,b,len(v),f,k]for a,b,v,f,k in edits]
def retry_locked(func,*args):
 import time
 for i in range(31):
  try:return func(*args)
  except PermissionError:
   if i==30:raise
   time.sleep(min(.22*(i+1),2.4))
def validate(files,allphotos=False):
 state=ar.Registry.model_validate_json(files[0])
 tree=ar.SpatialCatalog.model_validate_json(files[1])
 assert state.drama==tree.drama==drama.name
 state._space_ids=tree.validate_assets(state)
 state._spatial=tree
 er.inspect_catalog(drama,state,ar.fingerprint)
 count=0
 for item in state.assets:
  if (item.photo and allphotos)or item.id.startswith('xl98_'):
   retry_locked(ar.verify_file,drama.parent.parent,item);count+=1
 print('强 schema、空间树、复审引用、文件或照片回执核对',count,flush=True)
 return state
def read_live():
 paths=(drama/ar.CATALOG,drama/ar.SPACES)
 return paths,[p.read_bytes()for p in paths]
def apply(raw,documents,commit=False,tag='site'):
 paths,_=read_live()
 baseline=[json.loads(r)for r in raw]
 assert len(raw)==len(documents)==2
 replacements=[];audit=[]
 for path,old,doc,target in zip(paths,raw,baseline,documents):
  new,edits=patch(old,doc,target)
  replacements.append(new)
  print(path.name,'局部更新',len(edits),'处，字节差',len(new)-len(old),flush=True)
  audit.append(dict(file=path.name,before=sig(old),after=sig(new),changes=edits))
 state=validate(replacements,commit)
 if not commit or list(raw)==replacements:return state
 # Only staged individual values are edited in memory. Re-read the exact pair after
 # all slow work, just before replacing either file. Never modify a racing version.
 with ExitStack() as cleanup:
  copies={}
  for i,p in enumerate(paths):
   if raw[i]==replacements[i]:continue
   with tempfile.NamedTemporaryFile(mode='wb',dir=p.parent,prefix='.pal98-',suffix='.tmp',delete=False)as f:
    copies[i]=Path(f.name);cleanup.callback(copies[i].unlink,missing_ok=True)
    f.write(replacements[i]);f.flush();os.fsync(f.fileno())
  if read_live()[1]!=list(raw):raise RuntimeError('登记文件刚被他人更新，请重新加载增量')
  for i,p in enumerate(paths):
   if i not in copies:continue
   if i and p.read_bytes()!=raw[i]:raise RuntimeError('空间树刚被更新，保留对方改动并重新核对')
   os.replace(copies[i],p)
 history=root/'registration'
 history.mkdir(exist_ok=True)
 dump(history/(tag+'_'+sig(replacements[0])[:12]+'.json'),audit)
 assert read_live()[1]==replacements,'落盘后又有更新，需要检查'
 check=retry_locked(ar.registry,drama)
 print('在库实读',len(check.assets),len(check.environments),flush=True)
 return check
def restrict(before,modified,inst,allowed_cards,allowed_nodes):
 for base,new,field,names in [(before[0],modified[0],'buildings',inst),(before[0],modified[0],'environments',allowed_cards),(before[1],modified[1],'nodes',allowed_nodes)]:
  for k,v in new[field].items():
   if v!=base[field].get(k):assert k in names,(field,k)
 for f,i in [('assets',0),('passages',1)]:
  prev={ids(f,j):j for j in before[i][f]}
  for j in modified[i][f]:
   key=ids(f,j)
   if j!=prev.get(key):
    if f=='assets':
     assert key.startswith('xl98_')and 'island_pal98/'in j['path']and j['subject'] in set(inst)|set(allowed_cards)|set(allowed_nodes),key
    else:assert set(key[0]).issubset(allowed_nodes),key
