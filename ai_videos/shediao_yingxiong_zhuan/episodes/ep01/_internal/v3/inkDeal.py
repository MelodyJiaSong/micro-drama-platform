"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('inkCinema.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='430124f7134bcea555105d00fd832100cdc433f90954be41e275b58300229903'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("self.root=base/'sets'/pl/'cinema'","self.root=base/'sets'/pl/'nuit'/'cinema'")
_stage=_stage.replace("'extractCinema.py'","'extractDeal.py'")
exec(compile(_stage,str(_parent),"exec"))
