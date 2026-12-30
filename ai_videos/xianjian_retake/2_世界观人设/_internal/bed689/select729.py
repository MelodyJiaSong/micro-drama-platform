"""检查送审高清图、生成回执及来源。仅落盘完整、唯一的选片清单。"""
import os,sys,json,hashlib
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar
from tools.service_request import RequestLog
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(ver,folder='inn10',wide='inn10',plan='loftAfter4',side='loftAfter8',angled='loftAfter5',back='inn11'):
 m=R/ver;old=R/'m38'
 sel=read(old/'selection.json');alt=read(old/'variants.json')
 sel['inn']=['photos/'+folder+'/'+v+'.png' for v in ('front','reverse','side','wide','plan')]
 sel['inn'][3]='photos/'+wide+'/wide.png'
 sel['inn'][1:3]=['photos/'+back+'/'+v+'.png'for v in ('reverse','side')]
 alt['yuhang_after']['hall'][4]='photos/hallAfter4/plan.png'
 alt['yuhang_after']['loft'][2:]=['photos/'+f+'/'+key+'.png'for f,key in [(side,'side'),(angled,'wide'),(plan,'plan')]]
 log=RequestLog(R/'photos/v3/front.png').path
 events=ar.photo_events(log)
 ids={Path(row['request']['target']).resolve():code for code,row in events.items()if row.get('request',{}).get('target')and row.get('result',{}).get('response',{}).get('returncode')==0}
 output=[];seen=set();missing=[]
 for k,rooms in [('yuhang',sel),*alt.items()]:
  for name,views in rooms.items():
   assert len(views)==5
   for fn in views:
    p=R/fn
    if not p.exists()or p not in ids:missing.append(fn);continue
    with Image.open(p)as im:
     im.load();assert im.format=='PNG'and im.width>=1280 and im.height>=720
     pixel=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
    assert pixel not in seen
    seen.add(pixel)
    code=ids[p];event=events[code]
    refs=event['request']['request']['references']
    for ref in refs:assert sha(Path(ref['path']))==ref['sha256']
    result=event['result']['response'];raw=result.get('localArtifact',{})
    if 'sha256'in raw:assert raw['sha256']==sha(p)
    output.append(dict(instance=k,room=name,path=fn,sha256=sha(p),pixels=pixel,size=im.size,id=code,refs=[Path(q['path']).relative_to(R).as_posix() if Path(q['path']).is_relative_to(R) else q['path'] for q in refs]))
    if name=='inn'or 'hallAfter4' in fn or (k=='yuhang_after' and name=='loft'):print(fn,im.size,code,output[-1]['refs'],flush=True)
    if k=='yuhang_after':assert Path(refs[0]['path']).resolve()==R/sel[name][views.index(fn)]
 print(len(output),'verified','missing',missing,flush=True)
 if missing:sys.exit(2)
 assert len(seen)==65
 for tag,doc in [('selection',sel),('variants',alt),('photo729',output)]:
  dest=m/(tag+'.json')
  if dest.exists():assert read(dest)==json.loads(json.dumps(doc))
  else:dest.write_text(json.dumps(doc,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':check(*sys.argv[1:])
