"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('qaBrowserM.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='b4c62ae0178864dfe074d1aeafa8af23c47ccdad7a24553ba109833701acee97'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("(k+'_v3')","(k+('_review'if k=='board'else'_first'))")
_stage=_stage.replace('-N-','-K-')
exec(compile(_stage,str(_parent),"exec"))
