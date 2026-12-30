from pathlib import Path
import os, json, hashlib, sys, re, collections, datetime
root=Path(__file__).resolve().parents[6]
os.chdir(root)
sys.path.insert(0,str(root))
D=Path("ai_videos/xianjian_retake")
E=D/"episodes/ep01"
W=D/"2_世界观人设"
H=W/"_internal/hill_temple"
S=E/"_internal/scene_assets.json"
P=E/"previews/ep05_shilipo_temple_v1"
A=Path(".audit/adhoc_agents/2026-12-30/xianjian_retake-20261230-103307")
def get(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def out(data,n=None):print(json.dumps(data,ensure_ascii=False,indent=1)[:n])
def put(p,data):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def samp(d):print([(k, (len(v) if isinstance(v,(list,dict)) else str(v)[:125])) for k,v in d.items()])
R=D/'_internal/asset_registry.json'
def reg():
 r=get(R)
 return r,{x["id"]:x for x in r["assets"]} if isinstance(r["assets"],list) else r["assets"],{x["id"]:x for x in r["packages"]} if isinstance(r["packages"],list) else r["packages"]

Z=E/'_internal/ep05_temple_135'
V=E/'previews/ep05_shilipo_temple_v2'
PREV=get(P/'preview.json')
KEYS=[g['id'] for g in PREV['seedance']['groups']]
TMP=Z/'work'
EP=D/'episodes/ep01'
def read_source():
 sys.path.insert(0,str(H))
 import backlot
 photos={}
 for row in backlot.film().values():
  f,y=backlot.photo(row)
  assert y['path']==f.relative_to(root).as_posix()
  photos[row['shot']]=dict(**row,receipt=y)
 assert list(photos)==KEYS
 return photos
C1="李逍遥"
C6="醉道士"
C36="白苗使者"
PACK={C1:"c1_X48B-01",C6:"c6_base-01",C36:"c36_base-01"}
PROPS={'木头剑':'asset_ce0ba02aedb04dfe','酒葫芦':'asset_9d992e27b2b512e3','铁剑':'asset_f0c251ecc7cf0975'}
def ref(row):return {k:row[k] for k in ('id','version','sha256')}
def sig(d):return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
