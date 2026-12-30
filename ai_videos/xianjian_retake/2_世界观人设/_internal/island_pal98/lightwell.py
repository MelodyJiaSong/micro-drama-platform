"""重开工程，验证每个窗洞跨墙两向射线，仅允许真实的纱面。"""
import os,sys;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from levels import *
from clerestory import shop
def lintel(s,data):
 graph=bpy.context.evaluated_depsgraph_get()
 issues=[];rays=[]
 for h in data['transoms']:
  line=[]
  for a,b in [(h['start'],h['end']),(h['end'],h['start'])]:
   a,b=Vec(a),Vec(b);v=b-a;d=v.normalized();hits=[];limit=16
   while (b-a).dot(d)>.00012 and limit:
    hit,p,n,i,obj,m=s.ray_cast(graph,a,d,distance=(b-a).length)
    if not hit:break
    hits.append([obj.name,list(p)])
    a=p+.00033*d;limit-=1
   line.append(hits)
  if any({q[0]for q in lst}!={h['paper']}for lst in line):issues.append([h['wall'],h['paper'],[[q[0]for q in lst]for lst in line]])
  rays.append(line)
 return dict(apertures=data['transoms'],rays=rays,issues=issues)
def glass(ver,k):
 dst=D/ver;dst.mkdir(exist_ok=True)
 source,meta,s=load('v08',k)
 R=Set(s,'门窗与借光',k)
 meta['transoms']=shop(R)
 now=lintel(s,meta)
 print(k,'射线初测',len(now['issues']),str(now['issues'])[:810],flush=True)
 save(dst/(k+'_transom_v2.json'),now)
 if now['issues']:raise ValueError('窗洞未通')
 for c in list(bpy.data.collections):
  if not c.objects and not c.children:bpy.data.collections.remove(c)
 persist(dst,k,s,meta)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:glass(ver,k)
