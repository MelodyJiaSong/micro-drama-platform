from pathlib import Path
from copy import deepcopy
import sys,json,hashlib,zipfile,shutil,runpy
from case_data import *
H=Path(__file__).resolve().parent
R=Path.cwd()
app=R/'projects/ai_video_management'
sys.path[:0]=[str(R),str(app)]
from libs.infrastructure.readers.case_admission__reader import *
from tools.eval_case_bundle import package
from apps.case_admission_job import replay,blind
U=R/SUITE; V=R/PACKS; stage=H/'stage'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
g=lambda n:read_object(U/(n+'.json'))
S={n:g(n) for n in 'definitions admission common_review workspace replays blind_inputs presentation measurements measurement_examples image_scopes'.split()}
files={U/(k+'.json'):sha(U/(k+'.json')) for k in S}
pins={};changes={}; flows=[]; images=[];texts=[];pairs=[]
def original(p):
 files[p]=sha(p)
 return p.read_text('utf8')
def save(p,v):
 p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
for num,(k,label,scene,scope,problem,expect,criterion,good,bad,allowed,c1,c2,rule) in enumerate(specs,60):
 id=f'TC-{num:04}'
 img=rule in bodies
 sub='image'if img else 'prompt'
 (images if img else texts).append(k)
 loc='两栏等宽，取右半幅与单独附上的定稿图核对' if img else {'credit':'摘录、补充内容、画面逐字引文和演绎栏','break':'约定部件清单及落地后的两个部件状态'}.get(rule,'开头的约定及随后两镜的动作顺序')
 folder=stage/k; folder.mkdir(parents=True,exist_ok=True)
 assert id not in S['presentation'] and id not in g('retired') and not (V/k).exists()
 r=dict(id=id,label=label,task='observation',grader='paired',version='1',scope=scope,problem=problem,expectation=expect,criterion=criterion,positive=good,negative=bad,boundary=allowed,subject=sub,scoring='pair')
 entry=dict(dataset=k,case=k,source='before/input.json',locator=loc,defect=k,seal='')
 S['definitions'][k]=r;S['admission']['cases'].append(entry)
 row={**r,**entry,'policy':g('scoring')['pair']}
 ws=S['workspace'];dataset=deepcopy(next(u for u in ws['datasets'] if u['id']=='look-target'))
 dataset.update(id=k,name=label,description=scene);case=dataset['cases'][0];case.update(id=k,name=label,input=criterion);ws['datasets'].append(dataset)
 doc=dict(id=k,label=label,rule=criterion,summary=scene,controls=2,files=9 if img else 7)
 guide=dict(id=k,title=label,kind='pair',task=label,inputs=scene,focus=criterion,problem=problem,expectations=[expect],negative=bad,positive=good,images={},imageRole='evidence' if img else 'comparison',rubric=[dict(name='什么时候需要检查',standard=scope,before=scene,after=scene),dict(name='如何判断',standard=criterion,before=bad,after=good)],decision=read_object(V/'look-target/guide.json')['decision'],limits=allowed,literal='逐像素比较右半幅与单独提供的原图。仅按解码后的图像内容核对。' if img else '仅处理本例的明确句式。超出格式、前提缺失或有歧义时转人工复核。')
 inputs={}
 for idx,side in enumerate(['before','after']):
  subdir=folder/side;subdir.mkdir(exist_ok=True)
  text='' if img else example(rule)[idx]
  name='picture.png' if img else 'prompt.png'
  guide['images'][side]=side+'/'+name
  doc[side]=dict(image=side+'/'+name,title=['调整前','调整后'][idx],prompt=text,verdict=['未通过','通过'][idx],evidence=[bad,good][idx])
  if img:
   fixture(subdir,idx)
   doc[side]['reference']=side+'/reference.png'
   save(subdir/'input.json',{a:sha(subdir/a)for a in ['picture.png','reference.png']})
   inputs[side]={'image':blind._image((subdir/name).read_bytes()),'reference':blind._image((subdir/'reference.png').read_bytes())}
  else:
   inputs[side]={'text':text}
   save(subdir/'input.json',inputs[side]);write_text_png(subdir/name,text)
 save(folder/'guide.json',guide);save(folder/'case.json',doc)
 (folder/'run.py').write_text(runner+main,'utf8')
 (folder/'requirements.txt').write_text('Pillow==12.3.0\n','utf8')
 checker=runpy.run_path(str(folder/'run.py'))['check']
 assert checker(folder/'before') is False and checker(folder/'after') is True
 paths=[n.relative_to(folder).as_posix()for n in folder.rglob('*')if n.is_file()and n.name not in ('fixture.zip','case.zip','guide.json','manifest.json')]
 assert len(paths)==doc['files']
 save(folder/'manifest.json',{n:sha(folder/n)for n in sorted(paths)})
 with zipfile.ZipFile(folder/'fixture.zip','w')as pack:
  for n in sorted(paths+['manifest.json']):pack.writestr(zipfile.ZipInfo(n,(2026,12,25,0,0,0)),(folder/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
 package(folder,False)
 checks=verify_pack(folder,True);verify_guide(folder,row,checks)
 entry['seal']=row['seal']=seal(row,binding(dataset,case,{q['id']:q for q in ws['graders']}),checks)
 use='storyboard' if img else None
 if img:S['image_scopes'][id]=use
 validate_fields(row);profile=dict(basis='appearance-match' if img else 'prompt-contract',invariant=criterion,allowed=allowed,contexts=[c1,c2],version_digest=digest([row,use]))
 pins[k]=digest(profile);S['common_review'][k]=profile
 S['replays'][k]=replay.replay(folder,row,checks)
 for table in ['measurements','measurement_examples']:S[table][k]=deepcopy(S[table]['look-target'])
 S['presentation'][id]=dict(purpose='测试图片审查能不能发现上传包里指定的环境原图被简化布景图替换。',input='一张定稿客房图与一张并排展示两个上传文件的图片。',setup='左边是摆位示意，右边约定原样放入定稿图。仅替换右图，其他条件不动。',question=label,expected=expect,observe=criterion,correct=good,wrong=bad)
 S['blind_inputs'][id]=dict(seal=row['seal'],**{s:hashlib.sha256(blind.encode(q)).hexdigest()for s,q in inputs.items()})
 review=g('review/TC-0052' if img else 'review/TC-0046');review.update(id=id,title=label,defect=k,scope=dict(applies_when=scope,allowed_variation=allowed),problem=problem,expectation=expect)
 if img:review['scope']['image_use']=use
 for i,(tag,side) in enumerate([('negative','before'),('positive','after')]):
  def ref(name):return dict(path=(PACKS/k/side/name).as_posix(),sha256=checks[side+'/'+name])
  x=review['samples'][tag];x.update(locator=loc,fact=row[tag]);x['input']['file']=ref('picture.png' if img else 'input.json')
  if img:review['references'][i]=ref('reference.png')
 changes[U/'review'/(id+'.json')]=review
 flow=f'continuity("{scene}", "待测上传图分左右两栏。", "{loc}。", "{criterion}")' if img else f'prompt("{scene}", "{criterion}")'
 flows.append(f'  "{id}": {flow},\n')
 pairs.append('    "'+id+'": '+('{"image", "reference"}' if img else '{"text"}')+',\n')
 print(id,k,S['replays'][k]['observations'])
p=app/'libs/infrastructure/readers/case_admission__reader.py'
s=original(p);q='REVIEWED_MATCHERS = {\n';assert q in s;changes[p]=s.replace(q,q+''.join(f'    "{k}": "{v}",\n' for k,v in pins.items())).replace('COMMON_BASES = {\n','COMMON_BASES = {\n    "appearance-match": ("image", {"pair"}),\n')
p=app/'apps/case_admission_job/blind.py';s=original(p);assert s.count('"pulse-held")')==2
changes[p]=s.replace('"pulse-held")','"pulse-held", '+', '.join('"'+k+'"'for k in images)+')').replace('"unanswered-decision")','"unanswered-decision", '+', '.join('"'+k+'"'for k in texts)+')')
p=app/'tests/test_eval_blind.py';s=original(p);q='    "TC-0052":';changes[p]=s.replace(q,''.join(pairs)+q)
p=app/'apps/ui/src/lib/evalCaseFlows.ts';s=original(p);q='  "TC-0052":';changes[p]=s.replace(q,''.join(flows)+q)
p=app/'apps/ui/test/eval-suite.test.tsx';s=original(p);q='"pulse-held"]';changes[p]=s.replace(q,'"pulse-held", '+', '.join('"'+k+'"' for k in images)+']')
ws['revision']+=1
for k,v in S.items():changes[U/(k+'.json')]=v
if 'publish' in sys.argv:
 assert all(sha(p)==h for p,h in files.items())
 for k in pins:shutil.copytree(stage/k,V/k)
 for p,v in changes.items():
  temp=p.with_suffix('.pending-127')
  if p in files:
   assert sha(p)==files[p]
  else:assert not p.exists()
  if type(v)==str:temp.write_text(v,'utf8')
  else:save(temp,v)
  temp.replace(p)
 print('published')
