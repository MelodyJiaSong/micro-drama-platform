"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('fromSaved.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='90bbd43c182b08d4ac1e92dbe0adbc81f1bef96281e2d96bc6b33e83aad74b47'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("d=base/'sets'/pl/'cinema'","assert pl in ('bed','stop')\n d=base/'sets'/pl/'nuit'/'cinema'")
exec(compile(_stage,str(_parent),"exec"))
