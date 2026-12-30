"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('inkCinema.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='430124f7134bcea555105d00fd832100cdc433f90954be41e275b58300229903'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("base/'sets'/pl/'cinema'","base/'sets'/pl/'tailor'/'cinema'")
_stage=_stage.replace("base/'extractCinema.py'","base/'extractO.py'")
_stage=_stage.replace('   self.heads[np.where','   if not k:continue\n   self.heads[np.where')
_stage=_stage.replace("m['weights'][f,i,:,None,None]","m['weights'][f,i,:len(m['head'+str(i)]),None,None]")
exec(compile(_stage,str(_parent),"exec"))
