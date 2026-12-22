from shoot import *
key='ep1_s1_g5'
q=ledger(key)
row=read(q);f=work/'staging'/key/'new_url.mp4'
data=read(f.with_suffix('.json'));sid=data['submit_id']
assert row['sid']==sid and row['remote']=='success' and sha(f)==data['sha'] and not shot_take.media_problem(f,19)
if row['status']=='stored':
 assert row['sha']==data['sha'];quit()
r=read(shot_take.pending_file(ep,key,sid,'final'))
assert r['manifest']['prompt_sha256']==row['prompt']
exists=[t.parent for t in (pack(key).parent/'renders').glob('*/generation.json') if read(t)['submit_id']==sid]
folder=exists[0] if exists else shot_take.make_take(ep,key,sid,f,row['credits'],'seedance2.5',(r['prompt'],r['manifest']),meta=r['meta'])
movie=folder/read(folder/'generation.json')['video']
assert sha(movie)==sha(f)
row.update(status='stored',path=rel(movie),streams=probe(f)['streams'],sha=sha(f),saved=stamp(),refresh='同一已完成任务重新查询下载地址，核对原始提交记录和媒体')
save(q,row)
print('stored',rel(movie))

