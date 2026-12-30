"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('productionP.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='6ea14faeb3686ab21c61f7f29042019fcea88a3296a34c70e614de71b9552e46'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('import brush as ink','import brushJ as ink')
_stage=_stage.replace('import sprocket as cine','import sprocketJ as cine')
exec(compile(_stage,str(_parent),"exec"))
