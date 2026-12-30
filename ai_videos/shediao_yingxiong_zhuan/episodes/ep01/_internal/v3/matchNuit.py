"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('match.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='58e37cfab2fd20ff9f4198b21c445ef068991799807781c5ca8793a26abab7cf'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("path=base/'sets'/pl/'spatial';fp","path=base/'sets'/pl/'nuit'/'spatial';fp")
_stage=_stage.replace("orig=base/'sets'/pl;d","assert pl in ('bed','stop')\n orig=base/'sets'/pl/'nuit';d")
_stage=_stage.replace("('match.py',","('matchNuit.py',")
exec(compile(_stage,str(_parent),"exec"))
