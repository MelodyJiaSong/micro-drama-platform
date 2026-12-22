from status3 import *
q=subprocess.run([sys.executable,'tools/service_call.py','--target',rel(ep),'--','dreamina','list_task','--limit=80'],capture_output=True,encoding='utf8',check=True)
rows=json.loads(q.stdout);lst={j['prompt'].splitlines()[0]:j for j in rows if j.get('prompt','').startswith('ep1_')}
assert 'ep1_s30_g1' not in lst
recovered=[]
for k,j in read(I/'drama/submissions.json').items():
 assert k in lst and lst[k]['submit_id']==j['sid']
 if k in ('ep1_s23_g1','ep1_s23_g2','ep1_s24_g1','ep1_s25_g1','ep1_s28_g1','ep1_s29_g2'):
  z=read(run11/('recover_'+j['sid']+'.json'))
  assert z['state']=='fail' and not z['file'] and lst[k]['gen_status']=='fail'
  recovered.append(z)
assert len(recovered)==6
assert 'dreamina_cli_user_info' in (I/'preflight30.log').read_text('utf16')
save(I/'recover3.json',dict(checked=stamp(),failed=recovered,user_info=read(run11/'preflight.json'),on_service=[dict(key=k,id=j['sid'],status=lst[k]['gen_status']) for k,j in read(I/'drama/submissions.json').items()],reason='六组确认失败，另有一组在拉取用户资料阶段失败，服务任务列表二次核查无此任务。只修订这些镜头的机位与参考，保留已受理的其余十七组。'))
print('confirmed',len(recovered))
