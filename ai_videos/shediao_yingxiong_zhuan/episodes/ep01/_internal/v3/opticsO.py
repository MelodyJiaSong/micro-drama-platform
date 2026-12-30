"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('optics.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='18c1db9d04fd8fcaf18fe463b28497607c4b1db5861e405a8bce5bac58f37edd'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from reelsN import','from reelsO import')
_stage=_stage.replace("outdir=V/'glass'","outdir=V/'glassO'")
_stage=_stage.replace("m['weights'][j,i,:,None,None]","m['weights'][j,i,:len(m['head'+str(i)]),None,None]")
exec(compile(_stage,str(_parent),"exec"))
