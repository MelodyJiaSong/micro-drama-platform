"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('stageSound.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='712a4c6cc272618dfe04051f799a3e0eb14a5475118a332dc6fb162fe43166a5'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from sessionH import *','from sessionJ import *')
_stage=_stage.replace('supervision.json','supervisionJ.json')
_stage=_stage.replace(' assert error<1.e-5'," assert error<1.e-5\n # 单独调节已有录音剪段，不连带压低同一时刻的马蹄、刀甲和旁人。\n mods={('d21','惊嘶'):-5.8,('e19','嘶'):-5.6,('e19','铁坠'):-2.5,\n       ('c02','弦'):-3.0,('c02','折'):-3.9,('c03','弦'):-3.1,('c05','撞'):1.42,\n       ('c05','竹跌'):-2.6,('c05','跌地'):-3.75,('c05','投沙'):-4.24,\n       ('d30','单甲'):-2.25,('d30','断'):1.25,('d32','折'):2.28,('d32','撞'):-3.51,\n       ('d32','兵甲'):-2.9,('d33','木'):3.26,('d33','木闷'):1.81,('d33','碰铁'):-3.68,\n       ('d33','铁坠'):-2.73}\n used=[]\n for ev in get(M/'edits.json'):\n  key=ev['tag'],ev['cue']\n  if key not in mods:continue\n  start,n=ev['samples'];lo,hi=ev['band'];a,b=[round(x*A)for x in ev['source']]\n  x=fields.src(ev['file'])[a:a+b]\n  y=fields.filterit(fields.rateshift(x,ev['speed']),hi,lo).copy()\n  assert len(y)==n and ev['layer']=='spot'\n  y*=fields.fades(n,*ev['fades'])[:,None]\n  mult=min(lin(ev['level'])/getpeak(y),lin(ev['level']-7.1)/max(fields.volume(y)))\n  assert abs(db(mult)-ev['trim'])<.02\n  y*=mult;fields.panit(y,tuple(ev['pan'])if type(ev['pan'])is list else ev['pan'])\n  assert abs(db(getpeak(y))-ev['peak'])<.02\n  fx[start:start+n]+=(lin(mods[key])-1.)*y\n  used.append([ev['index'],*key,ev['time'],mods[key]])\n assert set(mods)=={(e[1],e[2])for e in used}\n dips=[(263.91,264.49,270.64,272.1,3.75),(505.02,505.82,507.42,508.11,3.26),(598.12,598.84,601.94,603.68,2.42)]\n for a,b,c,d,trim in dips:\n  lo,hi=round(a*A),round(d*A)\n  score[lo:hi]*=np.interp(np.arange(lo,hi)/A,[a,b,c,d],[1.,lin(-trim),lin(-trim),1.])[:,None]\n dump(folder/'spot_changes.json',dict(base=sha(M/'edits.json'),events=used,score=dips))\n")
_stage=_stage.replace("pack/'faders.npz',V/","pack/'spot_changes.json',pack/'faders.npz',V/")
exec(compile(_stage,str(_parent),"exec"))
