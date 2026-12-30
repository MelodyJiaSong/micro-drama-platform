"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('frameVoice.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='f1ca184e107f181e2ad54f3af0d1f53da03ce74fefdbd9ae6bd7bf5393a92067'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from voiceSupervisor import *','from voiceSupervisorJ import *')
_stage=_stage.replace('assert get(p)==retake(k)','assert get(p)==json.loads(json.dumps(compute(k))),k')
_stage=_stage.replace('supervision.json','supervisionJ.json')
_stage=_stage.replace("['frameVoice','voiceSupervisor'","['sessionJ','voiceSupervisorJ','frameVoice','voiceSupervisor'")
_stage=_stage.replace('def synchronize(h):',"def compute(k):\n  # A take may contain two lines and supply only one of them.\n  prev={}\n  try:\n   for id,txt in get(K/k/'slate.json').get('changed_lines',{}).items():\n    prev[id]=dict(lines[id]);lines[id].update(words=txt,characters=len(unpunct(txt)))\n   return retake(k)\n  finally:\n   for id,data in prev.items():lines[id].update(data)\ndef synchronize(h):")
exec(compile(_stage,str(_parent),"exec"))
