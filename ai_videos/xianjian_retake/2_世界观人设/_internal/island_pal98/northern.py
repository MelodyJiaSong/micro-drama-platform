"""在同一源工程完成宫殿、北桥、后山与洞天边缘。"""
import sys,os;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from levels import *
from intervention import *
def distant(R):
 # Gentle short distance attenuation for the island overview and the long stretch of open water.
 for m in bpy.data.materials:
  if not m.get('山岚'):continue
  m['山岚']='岛外山林：距离衰减系数 0.00315/m，仅远岸。'
  for n in m.node_tree.nodes:
   if n.type=='MATH'and n.operation=='MULTIPLY'and abs(n.inputs[1].default_value+.0077)<.00001:n.inputs[1].default_value=-.00315
   if n.type=='EMISSION'and abs(n.inputs[1].default_value-.481)<.0001:n.inputs[1].default_value=.37
def create(ver,k):
 file=D/ver;file.mkdir(exist_ok=True)
 _,meta,s=load('v07',k)
 R=Set(s,'仙岛 · 细部',k);R.extra=meta['cameras']
 illumination(R);adjustviews(R)
 meta['morphology']=retaining(R);meta['fruit']=fruit(R);meta['extras']=altar(R)
 distant(R);merge(R)
 meta['cameras']=R.extra
 s.camera=s.objects['stonegate_front'if k=='shuiyue'else 'after_palace_front']
 bpy.context.view_layer.update()
 persist(file,k,s,meta)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:create(ver,k)
