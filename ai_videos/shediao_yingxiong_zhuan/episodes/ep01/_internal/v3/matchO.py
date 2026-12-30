"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('matchX.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='ff37c6afdf45296ea86f9196616f4205f8a1984fe172b850440311145dbb9e34'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("path=base/'sets'/pl/'spatial';fp","path=base/'sets'/pl/'tailor'/'spatial';fp")
_stage=_stage.replace("orig=base/'sets'/pl;d","orig=base/'sets'/pl/'tailor';d")
_stage=_stage.replace("('matchX.py',","('matchO.py',")
exec(compile(_stage,str(_parent),"exec"))
