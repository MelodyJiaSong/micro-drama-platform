"""把保留的彩色空间作为出发点，输出可与同机位白模、Python 光栅和调光逐一核验的第二次表演。不修改第一轮。"""
import sys,os,hashlib,time,json,bpy,shutil
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import dig,read,save,root
def mount(pl,script,actor_list,spp,tag):
 d=V/'sets'/pl;out=d/'tailor';t=out/'cinema'
 assert (out/'scene.json').exists()==False or (t/'scene_binding.json').is_file()
 if (t/'scene_binding.json').is_file():
  old=read(t/'scene_binding.json')
  assert old['binding']['source_script']==dig(V/(script+'.py'))and dig(t/old['file'])==old['digest']
  print('沿用',pl,old['digest'],flush=True);return
 assert not any(t.glob('*.blend'))
 path=V/(script+'.py')
 ns=dict(__file__=str(path),__name__='tryon');exec(compile(path.read_text('utf8'),str(path),'exec'),ns)
 inp=read(d/'cinema/scene_binding.json');p=d/'cinema'/inp['file'];m=read(d/'scene.json')
 assert dig(p)==inp['digest'] and m['model']==inp['binding']['model'] and inp['binding']['sequence']==m['sequence']
 assert dig(d/'spatial'/(pl+'.blend'))==inp['digest']
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 s=ns['s']=bpy.context.scene
 s.frame_set(1);ns['device']()
 assert s.frame_end==m['cuts'][-1]['end']
 for obj in list(s.objects):
  k=int(obj.get('portrait',0))
  if k in actor_list:ns['makeup'](obj,k)
 cast=ns['animateSpeech'](s,m,actor_list)
 assert set(actor_list)==set(cast)
 gaps=[]
 if pl=='inn':
  ns['lighting'](s)
  gaps=ns['staging'](s)
 if 'special'in ns:ns['special'](s,pl)
 print('调度',pl,sorted(cast),len(gaps),max(gaps,default=0),flush=True)
 if gaps:assert max(gaps)[0]<.0001
 for tr in bpy.data.actions:
  for layer in tr.layers:
   for st in layer.strips:
    for channels in getattr(st,'channelbags',[]):
     for fc in channels.fcurves:
      for key in fc.keyframe_points:key.interpolation='LINEAR'
 # Keep editable object-level components and shape keys in the file. Only the drawing driver batches geometry.
 s.frame_set(1);s.render.filepath='//';s.cycles.samples=spp
 s.render.resolution_percentage=100
 assert s.render.fps==24 and s.render.engine=='CYCLES'
 bpy.context.view_layer.update()
 hashes=[script+'.py','sitprobe.py','articulate.py','retake/diction.json','mergeH.py','fromO.py','fromSaved.py',Path(__file__).name]
 h={p:dig(V/p)for p in hashes}
 report=dict(place=pl,input=inp['digest'],code=dig(path),actors=list(actor_list),diction=dig(V/'retake/diction.json'),notes='依临时对白窗口制作口型，无实录，待对音。',reached=gaps,clampMax=max(gaps,default=[0])[0],parent=inp)
 s['轮次']=tag;s['妆造脚本']=dig(path);s['原场景']=inp['digest'];s['口形']='依台词试排，非录音同步'
 t.mkdir(exist_ok=True,parents=True)
 fp=t/(pl+'_'+tag+'.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(fp),compress=True)
 assert fp.stat().st_size>100000
 save(out/'assembly.json',report);shutil.copyfile(d/'scene.json',out/'scene.json')
 signature={**read(d/'cinema/batch.json'),'spp':spp,'hashes':h,'mode':'film','batch':'1'}
 save(t/'batch.json',signature)
 binder={**inp['binding'],'source_script':dig(path),'spp':spp,'look':inp['digest'],'assembly':dig(out/'assembly.json')}
 receipt=dict(file=fp.name,digest=dig(fp),binding=binder,meshes=sum(ob.type=='MESH'for ob in s.objects))
 save(t/'scene_binding.json',receipt);print('场地',pl,receipt['digest'],receipt['meshes'],flush=True)
if __name__=='__main__':
 for arg in sys.argv[sys.argv.index('--')+1:]:
  pl,source,ids,spp,tag=arg.split('@')
  mount(pl,source,list(map(int,ids.split(','))),int(spp),tag)
