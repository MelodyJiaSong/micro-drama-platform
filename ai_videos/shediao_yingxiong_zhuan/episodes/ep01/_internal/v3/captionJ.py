"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('captionH.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='a563c00aeeef2975f8b6181678dd7e4f6f2c4b2a6bddc9a1b1c4ff4a6414dc9a'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('subtitles=header+cards',"cards=[v.replace('}官道上','}官道上\u3000包惜弱') for v in cards]\n subtitles=header+cards")
_stage=_stage.replace("if voice0=='段天德'and d['sid']=='d27':intro=True","if p in ('d04_1','d05_1','d34_1','d34_2','e10_1','e18_1','e11_1','e17_1'):intro=True\n  if voice0=='段天德'and d['sid']=='d27' and voice0 not in names:intro=True")
_stage=_stage.replace("mark(studio='studio4',tag='H')","mark(studio='studio5',tag='J')")
exec(compile(_stage,str(_parent),"exec"))
