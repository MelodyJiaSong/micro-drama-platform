"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('conformVoice.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='391508c9e2730e1a4d2978d99722ac0e31e3a61960fcc270507c8a19cff28150'
_stage=_parent.read_text("utf8")
_stage=_stage.replace(";assert e['usable']","\n if 'manual'in plan:\n  new=plan['manual'];assert plan['reason']and min(x[1]for x in new)>=0 and new[-1][-1]<=len(x)/A+.05\n  e=dict(e,chars=new,open=new[0][1],shut=new[-1][-1],before=0.,after=len(x)/A,duration=lines[id]['duration'],usable=True)\n assert e['usable']")
_stage=_stage.replace(" if plan.get('cut'):"," if plan.get('cut'):")
_stage=_stage.replace("asr=e['diff'])","asr=e['diff'],manual=plan.get('reason'),cast=t['cast'],words=t['transcript'])")
_stage=_stage.replace('  dryL[start:start+len(v)]+=v[:,None]*amps',"  stereo=v[:,None]*amps\n  if 'exporter' in globals():exporter(r,stereo)\n  dryL[start:start+len(v)]+=stereo")
exec(compile(_stage,str(_parent),"exec"))
