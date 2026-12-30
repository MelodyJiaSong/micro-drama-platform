"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('sprocket.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='7df0c2677f94f3539cbafc2c83e85479432a9af18fc943a014977cb4e6122854'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('dialogue.ass','dialogueJ.ass')
_stage=_stage.replace("timeline=sha(V/'timeline.json')","timeline=sha(V/'timelineJ.json'),base=sha(V/'timeline.json'),editing=sha(V/'masterJ.py')")
_stage=_stage.replace('from optFinish import *','from optFinish import *\nfrom masterJ import fp,pair,gray,deliver_audio,cue,fullWhite\ntl=cue')
_stage=_stage.replace("master/'negatives'","master/'releaseJ/negatives'")
_stage=_stage.replace('qc/film-','qc/film-J-')
_stage=_stage.replace('clone(gray(),graypath)','clone(fullWhite(),graypath)')
exec(compile(_stage,str(_parent),"exec"))
