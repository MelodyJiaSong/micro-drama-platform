"""逐张复核当前两套定装图及生成来源。旧版 59 张保持相同的内容和审计编号。"""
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
def check(ver,side='743',wide='742',plan='741',aside='After743',awide='After742',aplan='After741'):
 assert ver.startswith('m') and ver[1:].isdigit() and int(ver[1:])>=51
 m=R/ver;old=R/'m50'
 sel=read(old/'selection.json');alt=read(old/'variants.json')
 prev={p['path']:p for p in read(old/'photo729.json')}
 for grp,v in [(sel,(side,wide,plan)),(alt['yuhang_after'],(aside,awide,aplan))]:
  grp['loft'][2:]=['photos/loft'+n+'/'+key+'.png'for n,key in zip(v,['side','wide','plan'])]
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
     im.load();assert im.format=='PNG'and im.width>=1440 and im.height>=800
     pixel=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
    assert pixel not in seen
    seen.add(pixel)
    code=ids[p];event=events[code]
    refs=event['request']['request']['references']
    for ref in refs:assert sha(Path(ref['path']))==ref['sha256']
    result=event['result']['response'];raw=result.get('localArtifact',{})
    if 'sha256'in raw:assert raw['sha256']==sha(p)
    output.append(dict(instance=k,room=name,path=fn,sha256=sha(p),pixels=pixel,size=im.size,id=code,refs=[Path(q['path']).relative_to(R).as_posix() if Path(q['path']).is_relative_to(R) else q['path'] for q in refs]))
    if fn in prev:assert json.loads(json.dumps(output[-1]))==prev[fn],fn
    if name=='loft' and fn not in prev:print(fn,im.size,code,output[-1]['refs'],flush=True)
    if k=='yuhang_after':assert Path(refs[0]['path']).resolve()==R/sel[name][views.index(fn)]
 print(len(output),'verified','missing',missing,flush=True)
 if missing:sys.exit(2)
 assert len(seen)==65 and sum(x['path']in prev for x in output)==59
 for row in output:
  if row['room']=='loft' and row['instance']=='yuhang_after' and row['path'] not in prev:assert row['refs'][1]=='photos/loftAfter1/front.png'
 for tag,doc in [('selection',sel),('variants',alt),('photo729',output)]:
  dest=m/(tag+'.json')
  if dest.exists():assert read(dest)==json.loads(json.dumps(doc))
  else:dest.write_text(json.dumps(doc,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':check(*sys.argv[1:])
