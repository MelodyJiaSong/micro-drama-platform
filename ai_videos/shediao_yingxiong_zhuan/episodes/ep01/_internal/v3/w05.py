"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('w04.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='72855dbf9597ef42cdf3e9cbc1b1110f2be74d2b2cef4195b9909b7a9380cc04'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("dic=read(V/'retake/diction.json')","dic=read(V/'retake/spoken_last.json')")
_stage=_stage.replace("smile={'a11':","smile={'f18':{8:1.04},'f17':{6:-.196},'f19':{6:-.415},'f15':{8:.51},'f16':{8:.876},'a11':")
_stage=_stage.replace('r=.301-.022*x+.009*sin','r=.331-.018*x+.012*sin')
_stage=_stage.replace('center=(-.844,-1.733,.749)','center=(-.519,-1.733,.749)')
exec(compile(_stage,str(_parent),"exec"))
