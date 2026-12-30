"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('productionH.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='5495a35e0fdd11ffcaa364e0cbfa136d842b70d3ea40579cd0fcb6368a73fa35'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from productionP import','from productionJ import')
_stage=_stage.replace("'makeHero.py'","'makeLens.py'")
_stage=_stage.replace("'select.json'","'selectJ.json'")
_stage=_stage.replace("'dialogue.ass'","'dialogueJ.ass'")
_stage=_stage.replace('qc/film-','qc/film-J-')
_stage=_stage.replace('cine.clone(cine.gray(),graypath)','cine.clone(cine.fullWhite(),graypath)')
exec(compile(_stage,str(_parent),"exec"))
