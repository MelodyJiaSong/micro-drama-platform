"""Replay authentic receipts under an additional conservative text check. This is not a new isolated-model run."""
from core import *
from validate import judge, prompt
R=H.parent/'lotus_verify124'
sys.path.insert(0,str(R.resolve()))
from compare_prompt import run,compare_request,blind
r=read(R/'readiness.json')
def stricter(raw_text,accept):
 return accept and judge(raw_text) is not False
def score(case,d,second):
 row,profile,req=run.prepare(case)
 if second:req={k:compare_request(v) for k,v in req.items()}
 cfg=read(d/'run.json')
 assert cfg['case']==case and cfg['policy']==row['policy']and cfg['seal']==row['seal']
 trials=[dict(read(d/f'{i}.request.json'),receipt=read(d/f'{i}.receipt.json'))for i in range(1,5)]
 record,out=run.evaluate(row,profile,req,trials)
 assert out==read(d/'assessment.json')and record==read(d/'measurement.json')
 votes=[{},{}]
 for j,t in enumerate(trials):
  kind=run.TARGETS[case]
  x=run.decision(kind,t['receipt']['raw'])
  val=stricter(json.loads(t['request']['wire'])['prompt'],x) if kind=='llm'else x
  votes[j//2][t['side']]=val
 proposal=run.measure(case,profile,{'attempts':votes})
 result=run.replay(row,proposal,profile,{})
 print(case,'wording' if second else 'baseline',out['score'],'extra veto',result['score'],flush=True)
 return dict(path=d.as_posix(),input=sha(d/'measurement.json'),raw=out,attempts=votes,composite=result)
results={}
for case,v in r['isolated'].items():
 results[case]=[score(case,Path('.audit/eval_suite/isolated')/v['run'],False)]
 if run.TARGETS[case]=='llm':results[case].append(score(case,R/'isolated-comparison-v1'/case,True))
gs=read(H/'metadata.json')['seedance']['groups']
assert not prompt(gs)
cur=[judge(Path(g['promptPath']).read_text('utf8'))for g in gs]
assert False not in cur
write(H/'composite.json',dict(note='本地规则补充回放，不改动原模型记录。规则无适用条件时返回null，不能作通过证据。',rule=sha(H/'validate.py'),manifest=sha(H/'metadata.json'),results=results,current=cur))
assert all(item['composite']['status']=='pass'for history in results.values()for item in history)
