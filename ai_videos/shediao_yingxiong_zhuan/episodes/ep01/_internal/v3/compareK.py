"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('compareJ.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='4b9bbd1c76ff6a44c71ee1f4d475676e31e7e3e10452cff5d0d4b9b71e567001'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from masterJ import','from masterK import')
_stage=_stage.replace('cardsJ.json','cardsK.json')
_stage=_stage.replace('board-J-','board-K-')
exec(compile(_stage,str(_parent),"exec"))
