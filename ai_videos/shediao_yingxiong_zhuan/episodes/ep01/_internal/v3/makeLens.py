"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('makeHero.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='e6ba1cea931a5bf3bbdebfba156c0fe1df2e13f6d3d77fd669654a21fe511b42'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("'retake/diction.json','mergeH.py','timeline.json','dialogue.ass'","'retake/spoken_J.json','perfJ.py','performance.py','mergeH.py','timeline.json','dialogueJ.ass'")
_stage=_stage.replace('依据字幕试口型。尚无对白实录。','按第一集 SeedAudio 1.5 配音剪后时码，按词内分字估计口型，非动作捕捉。')
exec(compile(_stage,str(_parent),"exec"))
