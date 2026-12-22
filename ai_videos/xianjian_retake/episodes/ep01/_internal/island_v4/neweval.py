from scout import *
import sys
sys.path.insert(0,str(R/'projects/ai_video_management'))
from libs.infrastructure.readers.case_admission__reader import *
U=R/SUITE;V=R/PACKS; reg=CaseAdmission(R).registry;C=load_catalog(reg); g=lambda s:read_object(U/(s+'.json'))
from examples import cases,runner
from copy import deepcopy
from tools.eval_case_bundle import package
from apps.case_admission_job import replay,blind
import re,zipfile,runpy
app=R/'projects/ai_video_management';stage=I/'publishedtests';stage.mkdir(exist_ok=True)
S={n:g(n)for n in ['definitions','admission','common_review','workspace','replays','blind_inputs','presentation','measurements','measurement_examples']}
files={p:sha(p)for p in (U/(k+'.json')for k in S)}
def save(p,a):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n','utf8')
def samples(s):
 return {k:re.sub(r'\{(.*?)\|(.*?)\}',lambda m:m[j],s)for j,k in [(1,'after'),(2,'before')]}
def draw(p,text):
 pic=Image.new('RGB',(1000,490),'#11202a');d=ImageDraw.Draw(pic)
 font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
 d.line((56,53,124,53),fill='#8ed6ca',width=5);d.text((56,81),'拍摄提示词',font=font(26),fill='#99dece')
 y=156
 for part in text.strip('。').split('。'):
  part+='。'
  while part:
   d.text((56,y),part[:26],font=font(33),fill='#f1f3f2');y+=52;part=part[26:]
  y+=17
 assert y<524
 pic.save(p)
pins={};changes={}
def original(p):files[p]=sha(p);return p.read_text('utf8')
for idx,c in enumerate(cases,47):
 id='TC-%04d'%idx;k=c['key'];label=c['title'];folder=stage/k;folder.mkdir(exist_ok=True)
 assert id not in g('retired') and not (V/k).exists()
 r=dict(id=id,label=label,task='observation',grader='paired',version='1',scope=c['scope'],problem=c['problem'],expectation=c['expect'],criterion=c['criterion'],positive=c['good'],negative=c['bad'],boundary=c['allowed'],subject='prompt',scoring='pair')
 entry=dict(dataset=k,case=k,source='before/input.json',locator=c['location'],defect=k,seal='')
 S['definitions'][k]=r;S['admission']['cases'].append(entry)
 row={**r,**entry,'policy':g('scoring')['pair']}
 ws=S['workspace'];dataset=deepcopy(next(u for u in ws['datasets'] if u['id']=='look-target'))
 dataset.update(id=k,name=label,description=c['scene']);case=dataset['cases'][0];case.update(id=k,name=label,input=c['criterion']);ws['datasets'].append(dataset)
 doc=dict(id=k,label=label,rule=c['criterion'],summary=c['scene'],controls=2,files=7)
 guide=dict(id=k,title=label,kind='pair',task=label,inputs=c['scene'],focus=c['criterion'],problem=c['problem'],expectations=[c['expect'],c['allowed']],negative=c['bad'],positive=c['good'],images={},imageRole='comparison',rubric=[dict(name='什么时候需要检查',standard=c['scope'],before=c['control'],after=c['control']),dict(name='如何判断',standard=c['criterion'],before=c['bad'],after=c['good'])],decision=rd(V/'look-target/guide.json')['decision'],limits=c['allowed'],literal='两份提示词单独核对。只认示例中的明确句式，其他措辞或上下文缺失时请人复核。图中显示的就是实际受测文字。')
 txts=samples(c['stem'])
 for side,txt in txts.items():
  save(folder/side/'input.json',dict(text=txt))
  draw(folder/side/'prompt.png',txt)
  guide['images'][side]=side+'/prompt.png'
  doc[side]=dict(image=guide['images'][side],title='调整前' if side=='before'else '调整后',prompt=txt,verdict='未通过'if side=='before'else'通过',evidence=c['bad' if side=='before'else'good'])
 save(folder/'guide.json',guide);save(folder/'case.json',doc)
 (folder/'run.py').write_text(runner(c),'utf8')
 (folder/'requirements.txt').write_text('Pillow==12.3.0\n','utf8')
 check=runpy.run_path(str(folder/'run.py'))['inspect_text']
 for pair in [txts,samples(c['trial'][0])]:
  assert check(pair['before'])is False and check(pair['after'])is True
 for test in c['trial'][1:]:
  try:check(test)
  except ValueError:pass
  else:raise ValueError(test)
 paths=[n.relative_to(folder).as_posix()for n in folder.rglob('*')if n.is_file()and n.name not in ('fixture.zip','case.zip','guide.json','manifest.json')]
 assert len(paths)==7
 save(folder/'manifest.json',{n:sha(folder/n)for n in sorted(paths)})
 with zipfile.ZipFile(folder/'fixture.zip','w')as pack:
  for n in sorted(paths+['manifest.json']):pack.writestr(zipfile.ZipInfo(n,(2026,12,22,0,0,0)),(folder/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
 package(folder,False)
 checks=verify_pack(folder,True);verify_guide(folder,row,checks)
 entry['seal']=row['seal']=seal(row,binding(dataset,case,{q['id']:q for q in ws['graders']}),checks)
 validate_fields(row);profile=dict(basis='prompt-contract',invariant=c['criterion'],allowed=c['allowed'],contexts=c['contexts'],version_digest=digest([row,None]))
 pins[k]=digest(profile);S['common_review'][k]=profile
 S['replays'][k]=replay.replay(folder,row,checks)
 S['measurements'][k]=deepcopy(S['measurements']['look-target'])
 S['measurement_examples'][k]=deepcopy(S['measurement_examples']['look-target'])
 S['presentation'][id]=dict(question=label,expected=c['expect'],observe=c['criterion'],correct=c['good'],wrong=c['bad'])
 S['blind_inputs'][id]=dict(seal=row['seal'],**{s:hashlib.sha256(blind.encode({'text':q})).hexdigest()for s,q in txts.items()})
 review=g('review/TC-0046');review.update(id=id,title=label,defect=k,scope=dict(applies_when=c['scope'],allowed_variation=c['allowed']),problem=c['problem'],expectation=c['expect'])
 for tag,side in [('negative','before'),('positive','after')]:
  x=review['samples'][tag];x.update(locator=c['location'],fact=row[tag]);x['input']['file']=dict(path=(PACKS/k/side/'input.json').as_posix(),sha256=checks[side+'/input.json'])
 changes[U/'review'/(id+'.json')]=review
 print(k,id,S['replays'][k]['observations'],flush=True)
p=app/'libs/infrastructure/readers/case_admission__reader.py'
s=original(p);q='REVIEWED_MATCHERS = {\n';assert q in s;changes[p]=s.replace(q,q+''.join(f'    "{k}": "{v}",\n' for k,v in pins.items()))
p=app/'apps/case_admission_job/blind.py';s=original(p);q='"address-cue", "look-target")';assert s.count(q)==1;changes[p]=s.replace(q,'"address-cue", "look-target",\n                 '+', '.join('"'+k+'"'for k in pins)+')')
p=app/'tests/test_eval_blind.py';s=original(p);q='    "TC-0044":';changes[p]=s.replace(q,''.join('    "TC-%04d": {"text"},\n'%i for i in range(47,47+len(pins)))+q)
ws['revision']+=1
for k,v in S.items():changes[U/(k+'.json')]=v
save(stage/'review.json',pins)
if 'publish' in sys.argv:
 assert all(sha(p)==h for p,h in files.items())
 old=stage/'original'
 for k in pins:shutil.copytree(stage/k,V/k)
 for p,v in changes.items():
  temp=p.with_suffix('.publish-tmp')
  if p in files:
   q=old/p.relative_to(R);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
   assert sha(p)==files[p]
  else:assert not p.exists()
  if type(v)==str:temp.write_text(v,'utf8')
  else:save(temp,v)
  temp.replace(p)
 print('published')
