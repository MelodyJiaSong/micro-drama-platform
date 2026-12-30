"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('voiceSupervisor.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='24e0a834c55dca2bef82a831352ccd47ae05d521f8d7ac5e2993607e4b97bcf2'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from conformLive import *',"from conformLive import *\nimport conformLive\ndef selections():return get(V/'supervisionJ.json')\nconformLive.selections=selections")
exec(compile(_stage,str(_parent),"exec"))
