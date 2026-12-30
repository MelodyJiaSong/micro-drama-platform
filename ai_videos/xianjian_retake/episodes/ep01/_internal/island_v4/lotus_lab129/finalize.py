import sys, pathlib, json,zipfile,hashlib,shutil
from cases129 import fixture
from pathlib import Path
R=Path.cwd()
sys.path[:0]=[str(R),str(R/'projects/ai_video_management')]
from libs.infrastructure.readers.case_admission__reader import *
from tools.eval_case_bundle import package
from apps.case_admission_job import replay,blind
U=R/SUITE; V=R/PACKS; L=Path(__file__).resolve().parent
def save(f,v):
 t=f.with_suffix('.cc129')
 t.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
 t.replace(f)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reg=U/'admission.json'
catalog=load_catalog(reg)['cases']
stored={f:read_object(U/(f+'.json'))for f in ['blind_inputs','admission','common_review','workspace','replays','presentation']}
reader=R/'projects/ai_video_management/libs/infrastructure/readers/case_admission__reader.py'
text=reader.read_text('utf8')
flow=R/'projects/ai_video_management/apps/ui/src/lib/evalCaseFlows.ts'
ts=flow.read_text('utf8')
for i in range(62,73):
 id=f'TC-{i:04}';b=stored['presentation'][id]
 old=b['input']
 if not old.startswith('每次输入'):
  b['input']=('每次输入两张像素图。'if i<69 else '每次输入一份连续拍摄指令。')+old
  ts=ts.replace('"'+old+'"','"'+('参看基准画面中的固定标志和位置。' if i<69 else '读取不带样本标签的完整拍摄指令。')+'"')

 row=next(x for x in catalog if x['id']==id)
 key=row['dataset'];src=V/key; folder=L/'stage'/key
 if folder.resolve()==src.resolve():raise ValueError('alias')
 guide=read_object(folder/'guide.json')
 guide['rubric'][0]['before']=row['scope']
 guide['rubric'][0]['after']='沿用相同前提。'+row['scope']
 save(folder/'guide.json',guide)
 for ix,side in enumerate(['before','after']):
  if i>=69:continue
  f=folder/side;fixture(f,ix,key)
  save(f/'input.json',{t:sha(f/t) for t in ['reference.png','picture.png']})
  assert sha(f/'picture.png')!=sha(f/'reference.png')
 paths=sorted(read_object(folder/'manifest.json'))
 save(folder/'manifest.json',{n:sha(folder/n)for n in paths})
 with zipfile.ZipFile(folder/'fixture.zip','w')as pack:
  for n in sorted(paths+['manifest.json']):pack.writestr(zipfile.ZipInfo(n,(2026,12,27,0,0,0)),(folder/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
 package(folder,False)
 checks=verify_pack(folder,True)
 ws=stored['workspace']; d=next(y for y in ws['datasets'] if y['id']==key)
 new=seal(row,binding(d,d['cases'][0],{q['id']:q for q in ws['graders']}),checks)
 row['seal']=next(x for x in stored['admission']['cases'] if x['dataset']==key)['seal']=new
 profile=stored['common_review'][key];h=digest(profile)
 profile['version_digest']=digest([row,'storyboard' if i<69 else None])
 assert h in text
 text=text.replace(h,digest(profile))
 stored['replays'][key]=replay.replay(folder,row,checks)
 pack=stored['blind_inputs'][id];pack['seal']=new
 rev=U/'review'/(id+'.json');v=read_object(rev)
 for ix,side in enumerate(['before','after']):
  if i>=69:continue
  pair={'image':blind._image((folder/side/'picture.png').read_bytes()),'reference':blind._image((folder/side/'reference.png').read_bytes())}
  pack[side]=hashlib.sha256(blind.encode(pair)).hexdigest()
  v['references'][ix]['sha256']=sha(folder/side/'reference.png')
  v['samples'][['negative','positive'][ix]]['input']['file']['sha256']=sha(folder/side/'picture.png')
 save(rev,v);shutil.copytree(folder,src,dirs_exist_ok=True)
 print(id,new[:8],flush=True)
for k in ['blind_inputs','admission','common_review','replays','presentation']:save(U/(k+'.json'),stored[k])
reader.write_text(text,'utf8');flow.write_text(ts,'utf8')