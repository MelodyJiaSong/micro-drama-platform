"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('extractCinema.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='cf2e6c95dd4d1a396f8fd975f55d865b97cf59ef39461d5955a12edc78f7caf7'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("root=base/'sets'/pl","assert pl in ('stop','bed')\n root=base/'sets'/pl/'nuit'")
exec(compile(_stage,str(_parent),"exec"))
