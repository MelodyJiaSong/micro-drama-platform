"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('reelsM.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='435ab12e56b3e2041bac2358e5304bb72f9e511b93f72b7eedebfe05798cf0d4'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("def qclip(n):return V/'clipsM'/('%03d.mp4'%n)","nuit=set(get(V/'nuit.json'))\nassert nuit<=set(['bed','stop','deal'])\ndef alternate(pl):\n return V/'sets'/pl/'nuit' if pl in nuit else V/'sets'/pl\ndef qclip(n):\n d=V/'clipsM';d=d/'nuit' if tl[n-1]['place']in nuit else d\n return d/('%03d.mp4'%n)")
_stage=_stage.replace(" root=V/'sets'/pl\n return root/",' root=alternate(pl)\n return root/')
_stage=_stage.replace("if mode=='white' else V/'sets'/pl","if mode=='white' else alternate(pl)")
_stage=_stage.replace("  assert source['exporter']==sha(V/'extractCinema.py')","  assert source['exporter']==sha(V/('extractDeal.py' if pl=='deal' and pl in nuit else 'extractNuit.py'if pl in nuit else'extractCinema.py'))")
_stage=_stage.replace("sig['renderer']==sha(V/'inkCinema.py')","sig['renderer']==sha(V/('inkDeal.py' if pl=='deal' and pl in nuit else'inkNuit.py'if pl in nuit else'inkCinema.py'))")
_stage=_stage.replace('"file \'%03d.mp4\'"%q[\'n\']','"file \'%s\'"%qclip(q[\'n\']).relative_to(V/\'clipsM\').as_posix()')
_stage=_stage.replace("model=scene(q['place'])['model'],hashes=ids","parent=scene(q['place'])['model'],model=scene(q['place'],True)['model'],hashes=ids")
_stage=_stage.replace(" folder,sig=proof(q['place'],mode)\n span="," folder,sig=proof(q['place'],mode)\n if mode in ('ink','cinema'):assert sig['scene_binding']['digest']==scene(q['place'],True)['model']\n span=")
_stage=_stage.replace("def alternate(pl):\n return V/'sets'","atelier=set(get(V/'tailor.json'))\nassert atelier.isdisjoint(nuit)\ndef alternate(pl):\n if pl in atelier:return V/'sets'/pl/'tailor'\n return V/'sets'")
_stage=_stage.replace("d=d/'nuit' if","d=d/'tailor' if tl[n-1]['place']in atelier else d/'nuit' if")
_stage=_stage.replace("V/('extractDeal.py'","V/('extractO.py' if pl in atelier else 'extractDeal.py'")
_stage=_stage.replace("V/('inkDeal.py'","V/('inkO.py' if pl in atelier else 'inkDeal.py'")
_stage=_stage.replace("  sig['scene_binding']=b\n assert sig['frames']","  if pl in atelier:\n   report=get(root/'assembly.json');old=get(root.parent/'cinema/scene_binding.json')\n   assert b['binding']['look']==report['input']==old['digest']\n   assert b['binding']['assembly']==sha(root/'assembly.json')and b['binding']['source_script']==report['code']\n  sig['scene_binding']=b\n assert sig['frames']")
exec(compile(_stage,str(_parent),"exec"))
