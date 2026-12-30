"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('fourfold.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='1829d94a151231d00ae098689cb52ad4943334750b5ab46c54678de66acf2bb2'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from reelsO import *','from reelsO import *\nfrom productionP import rerouted')
_stage=_stage.replace('    if layer and mode==',"    if rerouted(q):p=p.parent/'tailor'/p.name\n    if layer and mode==")
exec(compile(_stage,str(_parent),"exec"))
