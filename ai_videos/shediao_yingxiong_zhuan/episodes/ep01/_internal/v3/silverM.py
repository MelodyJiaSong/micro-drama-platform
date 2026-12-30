"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('silverCheck.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='b27144a26c4837132ca08c1a675d73104b3dee2b47f9e4cfb7fc3a92b1ccf635'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("source=V/'sets/guo/tailor/cinema'\nsignature=read(source/'scene_binding.json')","source=V/'portraiture/guo/M'\nbind=read(source/'project.json')\nsignature=dict(file=bind['binding']['name'],digest=bind['model'])")
_stage=_stage.replace('郭家接触记录.json','郭家近景复测.json')
exec(compile(_stage,str(_parent),"exec"))
