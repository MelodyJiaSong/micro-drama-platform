"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('extractCinema.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='cf2e6c95dd4d1a396f8fd975f55d865b97cf59ef39461d5955a12edc78f7caf7'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("root=base/'sets'/pl","root=base/'sets'/pl/'tailor'")
_stage=_stage.replace("head=o.type=='MESH' and o.data.shape_keys and 'portrait'in o","head=o.type=='MESH' and o.data.shape_keys and ('portrait'in o or 'fitted_cloth'in o)")
_stage=_stage.replace("k=int(o['portrait'])","k=int(o.get('portrait',0))")
_stage=_stage.replace('assert 5<=len(expr)<=18','assert (5<=len(expr)<=18 if k else 1<=len(expr)<=49)')
_stage=_stage.replace("   uv=array(mesh.uv_layers['肖像投影'].data,'uv',2)\n   at=np.zeros((len(vv),2),'f');at[array(mesh.loops,'vertex_index',1,'i')]=uv\n   apply=array(mesh.color_attributes['皮肤边界'].data,'color',4)[:,0]","   if k:\n    uv=array(mesh.uv_layers['肖像投影'].data,'uv',2)\n    at=np.zeros((len(vv),2),'f');at[array(mesh.loops,'vertex_index',1,'i')]=uv\n    apply=array(mesh.color_attributes['皮肤边界'].data,'color',4)[:,0]")
_stage=_stage.replace("shapes['uv'+str(n)]=np.column_stack((at,apply))","if k:shapes['uv'+str(n)]=np.column_stack((at,apply))")
_stage=_stage.replace("weights=np.empty((s.frame_end,len(expressions),len(expressions[0])if expressions else 0),'f')","weights=np.zeros((s.frame_end,len(expressions),max([len(exp)for exp in expressions]+[0])),'f')")
_stage=_stage.replace('weights[f,i]=[q.value','weights[f,i,:len(pr)]=[q.value')
_stage=_stage.replace('expressions=[s.name for s in expressions[0]] if expressions else []','expressions=[[q.name for q in pr]for pr in expressions],cloth=[i for a,b,i,k in head_tags if not k]')
exec(compile(_stage,str(_parent),"exec"))
