"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('qaDesk.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='1d09eb1c9b7aa2617474afde1e9a8247556484eb0267025a5f5b6f58e41e6e0c'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('配音审听.html','精剪配音审听.html')
_stage=_stage.replace('qc/desk','qc/deskJ')
_stage=_stage.replace('master.currentTime>167.2','master.currentTime>167.18')
exec(compile(_stage,str(_parent),"exec"))
