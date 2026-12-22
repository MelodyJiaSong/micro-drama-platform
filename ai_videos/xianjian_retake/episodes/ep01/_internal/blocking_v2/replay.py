from common import *
from contract import EvalSuiteCommand,EvalSuiteReader,EvalSuiteWriter,ID
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import subprocess
cases=read(work/'independent.json')
reader=EvalSuiteReader(root);svc=EvalSuiteCommand(reader,EvalSuiteWriter(root))
ws=reader.workspace()
original=next((x for x in ws['datasets'] if x['id']==ID),None)
actual={}
targets=[]
for code,slug,title,shot,note in cases:
    folder=root/'ai_videos/_internal/eval_cases'/slug
    with TemporaryDirectory(prefix='case_') as t:
        loc=Path(t)
        assert not loc.resolve().is_relative_to(root)
        with ZipFile(folder/'fixture.zip') as z:z.extractall(loc)
        assert not any(p.is_symlink() for p in loc.rglob('*'))
        runs=[subprocess.check_output([sys.executable,'-I','run.py'],cwd=loc,text=True).strip() for _ in range(2)]
        assert runs[0]==runs[1] and json.loads(runs[0])=={'before':False,'after':True},slug
        actual[slug]=runs[0]
        print(slug, runs[0],flush=True)
        data=read(loc/'case.json')
        if original:
            ws['datasets'].append(dict(id=slug,name=title,description=note,version='1',cases=[dict(id=slug,name=title,input=data['rule'],reference='{"after": true, "before": false}',tags=['独立快照'],split='regression',grader_ids=['fixture-pair-exact'])]))
            ws['targets'].append(dict(id='frozen-'+slug,name=title,version='1',provider='local-contract-probe',model='none',prompt='python -I run.py',tools=[rel(folder/'run.py')],parameters=dict(case_path='/evals/dataset/'+slug,sha256=sha(folder/'fixture.zip')),notes='在仓库外解压独立快照，复跑两次。'))
        targets.append((slug,title,rel(folder/'fixture.zip')))
if original:
    ws['datasets'].remove(original)
    ws['graders']=[g for g in ws['graders'] if g['id']!='pal-violations']
    ws['targets']=[t for t in ws['targets'] if not t['id'].startswith(ID+'-')]
    ws['graders'].append(dict(id='fixture-pair-exact',name='独立正负对照',kind='exact',rule='',rubric='判定冻结负例拒绝且正例通过。',threshold=1,weight=1,critical=True,calibration=[]))
    ws=svc.save(ws)
log={}
for slug,title,path in targets:
    rec=svc.create(title,slug,'frozen-'+slug,'regression',1,1,ws['revision'])
    rec=svc.submit(rec['id'],1,[dict(trial_id=slug+':1',output=actual[slug],error='',trace=sha(root/path),artifacts=[path],cost=0,latency_ms=None)])
    assert rec['trials'][0]['judgements'][0]['score']==1
    log[slug]=dict(run=rec['id'],zip=sha(root/path),attempts=2,output=actual[slug])
save(work/'replay.json',log)
print(len(log),'independent cases verified')

