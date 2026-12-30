"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('produceP.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='29ca9730e337092a32bc146dff6985c27b11806c30427d78b4ab256b4187e71d'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("if 'special'in ns:ns['special'](s,pl)","if 'special'in ns:\n  ns['special'](s,pl);gaps=read(V/'retake'/script/'test.json')\n  # The shared extractor uses fitted_cloth as the generic non-face shape channel.\n  # Carry both the finger flexion and the eyelid curves into the Python raster pass.\n  for o in s.objects:\n   if o.type=='MESH'and o.data.shape_keys and 'portrait'not in o:\n    o['fitted_cloth']=1;o['形变通道用途']=o.name\n  assert not any(not ob.hide_render and ns['simple'](ob)=='食指轻点'for ob in s.objects)")
_stage=_stage.replace(' h={p:dig(V/p)'," hashes+=['retake/elbows07.json','retake/soupK07/poles.json','elbow_path.py','soupK07.py']\n h={p:dig(V/p)")
exec(compile(_stage,str(_parent),"exec"))
