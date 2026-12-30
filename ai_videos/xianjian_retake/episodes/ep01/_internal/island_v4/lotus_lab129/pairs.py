import sys, json,pathlib
repo=pathlib.Path.cwd()
sys.path[:0]=[str(repo),str(repo/'projects/ai_video_management')]
from apps.case_admission_job.replay import *
from libs.infrastructure.readers.case_admission__reader import CaseAdmission
c=CaseAdmission(repo)
w=read_object(c.registry.with_name('workspace.json'))
c.require(w,full=True)
results={}
for r in load_catalog(c.registry)['cases']:
 if r['grader']!='paired': continue
 f=repo/PACKS/r['dataset']
 rec=replay(f,r,verify_pack(f,True))
 results[r['id']]=rec
 print(r['id'], r['dataset'],str(rec['observations'][0])[:60],flush=True)
pathlib.Path(__file__).with_name('pairs.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
print(len(results))
