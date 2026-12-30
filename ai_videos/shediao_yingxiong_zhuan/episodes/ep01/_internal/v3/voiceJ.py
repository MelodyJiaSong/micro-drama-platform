"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('voiceExport.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='6b50ad91027baf9148f564aff479d64bbc04c38fb80cdb6e8aff6c302a5cbacc'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from sessionH import *','from sessionJ import *')
_stage=_stage.replace('第一集对白','精剪对白')
exec(compile(_stage,str(_parent),"exec"))
