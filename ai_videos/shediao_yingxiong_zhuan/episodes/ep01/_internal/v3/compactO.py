"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('compactM.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='20e0a569e05dc5ad4dad0edcff62746ac2c36f4b5487c260e3cd41193222ffe4'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from packM import','from packN import')
_stage=_stage.replace("root=V/'refM'/gid","root=V/('setN' if pl in nuit else'refM')/gid")
_stage=_stage.replace("edition='3M'","edition='3N'")
_stage=_stage.replace('else sun[pl])',"else'天亮后的客舍。晨光从窗棂落在素结和灰白布面上。' if k=='f07' else'夜深灯火将熄，窗纸照进蓝色月光。' if k=='f06' else sun[pl])")
_stage=_stage.replace('from packN import','from packO import')
_stage=_stage.replace("root=V/('setN' if pl in nuit else'refM')/gid","root=V/'refO'/gid")
_stage=_stage.replace('inputsM.json','inputsO.json')
_stage=_stage.replace('filmingM.json','filmingO.json')
_stage=_stage.replace("'3N'","'3O'")
exec(compile(_stage,str(_parent),"exec"))
