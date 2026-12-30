"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('releaseM.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='8b7420dacafca1d55c50edbaedf7b7d3f9ee3581c686b34ad66e1ae5aa9016b8'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from compactN import','from compactO import')
_stage=_stage.replace('inputsM.json','inputsO.json')
_stage=_stage.replace("version='v3N'","version='v3O'")
_stage=_stage.replace('夜间守床、客店铺草和递包袱已重排。','江岸赏钱、雪夜公文、夜间守床和铺草递包袱都已重排。')
exec(compile(_stage,str(_parent),"exec"))
