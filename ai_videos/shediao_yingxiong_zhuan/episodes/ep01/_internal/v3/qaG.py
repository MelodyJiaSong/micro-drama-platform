"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('qaCompact.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='8553773282b2fef19c95898cf4d1ca163378af3ad365c3bbedd527780fe7b55e'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from reels import *',"from reels import *\ndef title(k):return P/(k+'_voiced')\ndef fp(k):return title(k)/(k+'.mp4')\ndef pair(k):return title(k)/'pair.mp4'\ndef gray(k='board'):return title(k)/'white.mp4'")
_stage=_stage.replace('inputsF.json','inputsG.json')
_stage=_stage.replace('attachments-F','attachments-G')
_stage=_stage.replace('-playback.json','-G-playback.json')
exec(compile(_stage,str(_parent),"exec"))
