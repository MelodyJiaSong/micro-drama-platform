"""在现有字节上拼接余杭客栈字段差异，保留其他区域的排版、顺序和行尾。"""
import hashlib,os,json,re,uuid,contextlib
from pathlib import Path
from catalog698 import guard_registry, read, regpath, sha
def hx(v):return hashlib.sha256(v).hexdigest()
def compile_delta(raw,updated):
 old=json.loads(raw)
 text=raw.decode('utf-8')
 decoder=json.JSONDecoder()
 nl='\r\n' if '\r\n'in text else '\n'
 skip=re.compile(r'\s*').match
 edits=[]
 def emit(item,depth):
  return json.dumps(item,ensure_ascii=False,indent=2,allow_nan=False).replace('\n',nl+'  '*depth)
 def field(x,y,start,end,path):
  if x==y:return
  depth=len(path)
  if isinstance(x,dict)and isinstance(y,dict) and tuple(x)==tuple(y):
   pos=skip(text,start+1).end()
   for ix,(k,v) in enumerate(x.items()):
    if ix:
     assert text[pos]==','
     pos=skip(text,pos+1).end()
    label,off=decoder.raw_decode(text,pos)
    assert label==k
    pos=skip(text,off).end()
    assert text[pos]==':'
    pos=skip(text,pos+1).end()
    val,off=decoder.raw_decode(text,pos);assert v==val
    field(v,y[k],pos,off,path+(k,))
    pos=skip(text,off).end()
   assert pos==end-1 and text[pos]=='}'
  elif isinstance(x,list) and isinstance(y,list) and x and (len(x)==len(y) or (path in [('assets',),('passages',)] and len(y)>len(x))):
   pos=skip(text,start+1).end()
   for ix,v in enumerate(x):
    if ix:
     assert text[pos]==','
     pos=skip(text,pos+1).end()
    val,off=decoder.raw_decode(text,pos)
    assert val==v
    if path==('assets',):assert v['id']==y[ix]['id']
    if path==('passages',):assert v['start']==y[ix]['start'] and (v==y[ix] or v['start'].startswith('yuhang.'))
    field(v,y[ix],pos,off,path+(ix,))
    pos=skip(text,off).end()
   assert pos==end-1 and text[pos]==']'
   if len(y)>len(x):
    tail=''.join(','+nl+'  '*(depth+1)+emit(q,depth+1)for q in y[len(x):])
    edits.append((off,off,tail,path+('+',)))
  else:
   # Top-level containers cannot be replaced. For changed rows retain all children
   # that are identical by value and spelling in the source data.
   if not path or path in [('assets',),('nodes',),('environments',),('buildings',),('groups',),('passages',)]:
    raise ValueError('禁止替换清册根级结构 '+str(path))
   edits.append((start,end,emit(y,depth),path))
 start=skip(text).end()
 _,end=decoder.raw_decode(text,start)
 assert skip(text,end).end()==len(text)
 field(old,updated,start,end,())
 buf=[];pos=0
 for a,b,replacement,path in edits:
  assert a>=pos and a<=b
  buf.extend([text[pos:a],replacement]);pos=b
 buf.append(text[pos:]);new=''.join(buf).encode('utf8')
 assert json.loads(new)==updated
 return new,dict(old=hx(raw),new=hx(new),patches=len(edits),replacedCharacters=sum(b-a for a,b,_,_ in edits),paths=[list(item[3]) for item in edits])
def replace_exact(file,expected,payload):
 assert hx(file.read_bytes())==expected,('文件已并发变化',str(file))
 name=file.with_name(file.name+'.inn-'+str(uuid.uuid4().hex)+'.partial')
 with name.open('xb')as fh:
  fh.write(payload);fh.flush();os.fsync(fh.fileno())
 try:
  assert sha(name)==hx(payload)
  assert sha(file)==expected,('已发生并行更新',str(file))
  name.replace(file)
 finally:
  if name.exists():name.unlink()
def reg_edit(reg,expected,receipt):
 raw=regpath.read_bytes();assert hx(raw)==expected
 guard_registry(json.loads(raw),reg)
 payload,ledger=compile_delta(raw,reg)
 assert ledger['patches']>0
 receipt.parent.mkdir(parents=True,exist_ok=True)
 with receipt.open('x',encoding='utf8',newline='\n')as output:
  json.dump(ledger,output,ensure_ascii=False,indent=2)
 replace_exact(regpath,expected,payload)
 assert sha(regpath)==ledger['new']
def sample():
 from catalog698 import R
 import sys,runpy
 src=runpy.run_path(str(R/'publishInn698.py'))
 for f,o in src['files'].items():
  data=f.read_bytes()
  output,delta=compile_delta(data,o)
  print('verified',f.name,'patches',delta['patches'],'characters',delta['replacedCharacters'],'total',len(data),flush=True)
 for sep in ['\r\n','\n']:
  initial=('{'+sep+'  "assets": [{"id":"old", "x": "A"}],'+sep+'  "others": [  2,   42 ]'+sep+'}').encode()
  mod=json.loads(initial);mod['assets'][0]['x']='E';mod['assets'].append({'id':'new'})
  payload,delta=compile_delta(initial,mod)
  assert b'"others": [  2,   42 ]'in payload and delta['patches']==2
 print('PASS byte-preserving patch tests')
if __name__=='__main__':sample()

