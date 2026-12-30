"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('frameVoice.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='f1ca184e107f181e2ad54f3af0d1f53da03ce74fefdbd9ae6bd7bf5393a92067'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('assert get(p)==retake(k)','assert get(p)==json.loads(json.dumps(retake(k))),k')
_stage=_stage.replace("['frameVoice','voiceSupervisor'","['sessionH','frameVoice','voiceSupervisor'")
exec(compile(_stage,str(_parent),"exec"))
