"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('produceP.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='29ca9730e337092a32bc146dff6985c27b11806c30427d78b4ab256b4187e71d'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("if 'special'in ns:ns['special'](s,pl)","if 'special'in ns:\n  ns['special'](s,pl);gaps=read(V/'retake'/script/'gaps.json')\n  for o in s.objects:\n   if o.type=='MESH'and o.data.shape_keys and 'portrait'not in o:o['fitted_cloth']=1;o['形变通道用途']=o.name")
_stage=_stage.replace("shutil.copyfile(d/'scene.json',out/'scene.json')","save(out/'scene.json',dict(m,anchors=[n for n in m['anchors'] if n in s.objects and not s.objects[n].get('先前置景',False)]))")
exec(compile(_stage,str(_parent),"exec"))
