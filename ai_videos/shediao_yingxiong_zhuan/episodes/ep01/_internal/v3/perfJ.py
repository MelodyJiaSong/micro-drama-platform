"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('performance.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='18fe02097ea85f43f73ecbf8902ecda82bca5bfcc10d5e0d13651953daf432bb'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from sessionH import *','from sessionJ import *')
_stage=_stage.replace('supervision.json','supervisionJ.json')
exec(compile(_stage,str(_parent),"exec"))
