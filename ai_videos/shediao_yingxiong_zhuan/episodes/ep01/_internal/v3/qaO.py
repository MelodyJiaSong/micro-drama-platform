"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('qaM.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='7b8efddcb5c6bca50d5fe88c745a1b4b4a9da09a78a013cf597292fd6d92f267'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from reelsN import','from reelsO import')
_stage=_stage.replace('inputsM.json','inputsO.json')
exec(compile(_stage,str(_parent),"exec"))
