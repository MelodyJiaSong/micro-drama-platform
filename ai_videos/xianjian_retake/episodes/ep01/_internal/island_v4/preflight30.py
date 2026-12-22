from send import *
k='ep1_s30_g1'
a=read(I/'history.json');orig=read(run11/'submissions.json')
assert {x['key']:x['submit_id']for x in a}=={k:v['sid']for k,v in orig.items()} and set(keys)-set(orig)=={k}
log=(I/'send1.log').read_text('utf16')
assert k+' 回执读不出：do request: Get' in log and '/dreamina_cli_user_info": context deadline exceeded' in log
shoot.work=run11;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(run11/'scope.json')
p=shoot.ledger(k);j=read(p)
assert j['status']=='check'and not j.get('sid') and sha(run11/'ready.json')==sha(drama/'production_checklist.json')
shoot.guard(k)
q=run11/'not_accepted'/p.name
assert not q.exists()
save(run11/'preflight.json',dict(key=k,request=j['attempt'],stage='GET dreamina_cli_user_info 获取用户资料时失败；生成接口尚未执行。服务任务清单含同批另外23个任务，含上传阶段失败的所有 ID，无本任务。沿用同一请求。',tasks=sha(I/'history.json')))
p.rename(q);row=shoot.submit(k);assert row['attempt']==j['attempt']
if row['status']=='pending':shoot.collect(row)
