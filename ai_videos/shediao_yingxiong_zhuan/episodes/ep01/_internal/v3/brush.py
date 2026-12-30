"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('sprocket.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='7df0c2677f94f3539cbafc2c83e85479432a9af18fc943a014977cb4e6122854'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from optFinish import *','from pigments import *')
_stage=_stage.replace("master/'negatives'","master/'prints'")
_stage=_stage.replace("grade=sha(V/'optFinish.py')","grade=sha(V/'pigments.py'),auxiliary=sha(V/'optFinish.py'),parent=sha(V/'sprocket.py')")
_stage=_stage.replace('shutter=149,grain=1.147',"shutter=94,grain='rice paper'")
_stage=_stage.replace('soft grade · 3D motion · real exposure','paper and ink · Python raster · 3D motion')
_stage=_stage.replace("proof(pl,'cinema')","proof(pl,'ink')")
_stage=_stage.replace("sequence(q,'cinema')","sequence(q,'ink')")
_stage=_stage.replace('assert original==root',"assert original==root/'ink'and g['master']==scene_info['performances'] and g['motion']==scene_info['geometry']")
_stage=_stage.replace('final=finish(raw','final=ink_finish(raw')
_stage=_stage.replace("'film'","'python'")
_stage=_stage.replace('qc/film-','qc/python-')
_stage=_stage.replace("'proof_'","'inkproof_'")
_stage=_stage.replace('显影','印样')
exec(compile(_stage,str(_parent),"exec"))
