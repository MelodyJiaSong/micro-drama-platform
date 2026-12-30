"""核对有效库、贴图、外部文件与仅用于附加追溯的弱引用。"""
from pathlib import Path
import sys,hashlib,json,collections,bpy
root=Path.cwd()
ver,kind=sys.argv[sys.argv.index('--')+1:]
tmproot=root/'.audit/inn698lab'/ver
lab=root if kind=='active'else tmproot
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
reports={}
for key in ['yuhang_after','yuhang']:
 path=lab/Path(__file__).resolve().parent.relative_to(root)/ver/(key+'_689.blend')
 digest=sha(path)
 bpy.ops.wm.open_mainfile(filepath=str(path))
 scene=bpy.context.scene;assert scene.name==key and len(scene.objects)==36464
 def paths():
  return collections.Counter(str(Path(p).resolve())for p in bpy.utils.blend_paths(absolute=True,packed=False) if p)
 raw=paths();weak=collections.Counter();examples={};weaktypes=collections.Counter()
 missing=[];linked=[];files=[];loose=[];diagnostics={}
 for prop in bpy.data.bl_rna.properties:
  if prop.type!='COLLECTION' or prop.identifier=='all_ids':continue
  data=getattr(bpy.data,prop.identifier)
  for item in data:
   lib=getattr(item,'library',None)
   if getattr(item,'is_missing',False):missing.append([prop.identifier,item.name])
   if lib and not lib.packed_file:linked.append([item.name,lib.name])
   ref=getattr(item,'library_weak_reference',None)
   if ref is not None:
    assert not lib and not item.is_missing
    q=str(Path(bpy.path.abspath(ref.filepath)).resolve());weak[q]+=1
    weaktypes[prop.identifier]+=1
    if q not in examples:examples[q]=[prop.identifier,item.name,ref.id_name,bool(lib),item.users]
   if prop.identifier in ('images','libraries','sounds','cache_files','fonts','movieclips','volumes','texts','pointclouds'):
    q=getattr(item,'filepath','')
    if q and not q.startswith('<'):
     a=[prop.identifier,item.name,q,bool(getattr(item,'packed_file',None)),bool(lib),item.users]
     files.append(a)
     if not a[3]:loose.append(a)
 libnames=[(q.name,len(q.packed_file.data)if q.packed_file else 0,hashlib.sha256(q.packed_file.data).hexdigest() if q.packed_file else '') for q in bpy.data.libraries]
 diagnostics['before']=dict(raw)
 print('FILE',key,digest[:10],'RAW',raw,'weak',weak,'categories',weaktypes,'example',list(examples.values())[:2],'entries',len(files),'unpacked',len(loose),'missing',len(missing),'linked',len(linked),flush=True)
 print('LIVE',libnames,loose[:4],flush=True)
 print('REPORT',bpy.ops.file.report_missing_files(),flush=True)
 print('USERS',len(bpy.data.user_map()),flush=True)
 active=raw-weak
 assert sha(path)==digest and len(libnames)==2 and all(size>1024 for _,size,_ in libnames)
 assert not missing and not linked and not loose and not active and weak==raw,(missing,linked,loose,active,weak,raw)
 assert all(q.endswith('transfer.blend') for q in raw)
 reports[key]=dict(program=sha(Path(__file__)),project=digest,libraries=libnames,missing=missing,linked=linked,unpacked=loose,raw=dict(raw),weak=dict(weak),examples=examples,types=dict(weaktypes),unexplained=dict(active))
 dest=tmproot/(kind+'_dependencies.json')
 dest.write_text(json.dumps(reports,indent=2,ensure_ascii=False),'utf8')
 print('UNEXPLAINED',active,flush=True)
print('DONE',flush=True)

