from proof import *
from projects.ai_video_management.libs.common.game_capture import CastingIndex
import zipfile,shutil,copy
from urllib.parse import urlencode
gallery='http://127.0.0.1:8766/drama?'+urlencode(dict(drama=rel(project),deck='game',scene='G001',view='casting',who='c1_李逍遥'),safe='/')
label='李逍遥 · 新试镜 X36–X45'
cardurl='http://127.0.0.1:8766/drama?drama='+rel(project)+'&deck=cast&id=c1'
archive=dest/'X36-X45.zip'
nav=project/'2_世界观人设/_internal/review_navigation.json'
previous=cast/'v4/index.json'
def bundle(path,raw):
 tmp=path.with_suffix('.inprogress')
 with zipfile.ZipFile(tmp,mode='w',compression=zipfile.ZIP_STORED)as z:
  for f,code in raw:z.write(f,code)
 with zipfile.ZipFile(tmp)as z:
  assert z.testzip() is None and len(z.namelist())==len(raw)
  for f,k in raw:assert hashlib.sha256(z.read(k)).hexdigest()==sha(f)
 tmp.replace(path)
def publish():
 meta=read(base/'descriptions.json')
 prior=read(previous)
 idx=copy.deepcopy(prior)
 idx['edition']='v5'
 x,s=idx['roles']
 x['caption']='X36–X45 · 余杭客栈试装 · 宽肩收腰，旧版 X28 仍在试片定妆中'
 s['caption']='上轮李大娘试镜照 · 已选 S33'
 x['options']=[]
 events=receipts()
 ledger={}
 names=['X'+str(i)for i in range(36,46)]
 for code in names:
  fn=dest/(code+'.png');src=dest/(meta[code][2]+'.png') if len(meta[code])>2 else fn
  proof=check(src,events)
  if not src==fn:
   if fn.exists()and sha(fn)!=sha(src):
    z=base/'unused';z.mkdir(exist_ok=True)
    assert not (z/fn.name).exists()
    shutil.copy2(fn,z/fn.name)
   shutil.copy2(src,fn)
  ledger[code]=proof
  x['options'].append(dict(code=code,trait=meta[code][0],note=meta[code][1],sha256=proof['sha256']))
 assert len(set(p['sha256']for p in ledger.values()))==10
 for o in s['options']:
  f=previous.parent/(o['code']+'.png')
  assert f.exists() and sha(f)==o['sha256']
  d=dest/f.name
  if d.exists():assert sha(d)==sha(f)
  else:shutil.copy2(f,d)
 assert sha(outfit)=='049e80ad3b08c17b5db813cff64b604ad23fc52d4aef92aa65e571b7487ae9ab'
 CastingIndex.model_validate(idx)
 bundle(archive,[(dest/(k+'.png'),k+'.png')for k in names])
 bundle(dest/'G001-cast.zip',[(dest/(o['code']+'.png'),r['name']+'/'+o['code']+'.png') for r in idx['roles']for o in r['options']])
 save(base/'render_receipts.json',ledger)
 save(base/'index.json',idx)
 assert read(cast/'index.json') in [prior,idx]
 save(cast/'index.json',idx)
 h=sha(nav)
 n=read(nav)
 link=dict(scene='G001',character='c1_李逍遥',label=label)
 assert n['casting'].get('c1') in (None,link)
 if not n['casting'].get('c1'):
  n['casting']['c1']=link
  assert h==sha(nav)
  save(nav,n)
 page=outfit.with_suffix('.md')
 text=page.read_text(encoding='utf8')
 if gallery not in text:
  marker='[人物卡与实机对照]'
  assert marker in text
  new='[第五轮选角 · X36–X45]('+gallery+')　这一轮比较眉眼、脸型与肩腰比例，X28 继续用于现有试片。\n\n'
  page.write_text(text.replace(marker,new+marker,1),encoding='utf8',newline='\n')
 print(gallery,flush=True)
if __name__=='__main__':publish()

