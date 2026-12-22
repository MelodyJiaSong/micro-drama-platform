from sluice_receipt import *
from sluice_shoot import shoot
rows=[]
for k,key,j in listed():
 lp=shoot.ledger(k)
 row=read(lp)
 assert row['status']=='check'
 prompt=(pack(k)/'prompt.txt').read_text('utf8')
 opts=[t for t in read(delta/'submitted.json')if t['prompt']==prompt.rstrip() and t['gen_task_type']=='multimodal2video']
 assert len(opts)==1 and '--prompt='+prompt.rstrip() in j['request']['argv'] and '--video_resolution=720p' in j['request']['argv']
 t=opts[0];sid=t['submit_id']
 assert not list((pack(k).parent/'renders').glob('*/'+sid+'*'))
 sdk=read(pack(k)/'manifest.json')
 assert [sha(pack(k)/r['upload']) for r in sdk['refs']]==[x['sha256']for x in j['request']['files']]==shoot.scope['packs'][k]['uploads']
 assert sdk['prompt_sha256']==row['prompt']
 pend=shot_take.pending_file(ep,k,sid,'final')
 assert not pend.exists()
 meta=dict(stage='final',resolution='720p',no_draft='用户明确要求本场重拍出正片，沿用已确认的 Seedance 720p 和声音。'+shoot.auth)
 audit=dict(source=rel(delta/'submitted.json'),original=j['request_id'],provider=key,matched_by='list_task exact full prompt plus request log upload hashes',recovered=stamp())
 save(pend,dict(prompt=prompt,manifest=sdk,meta=meta,recovery=audit))
 row.update(status='pending',sid=sid,credits=t['commerce_info']['credit_count'],receipt=audit)
 save(lp,row);rows.append(row)
print('Recovered',len(rows),flush=True)
with ThreadPoolExecutor(4)as pool:
 calls=[pool.submit(shoot.collect,row)for row in rows]
 for f in calls:f.result()

