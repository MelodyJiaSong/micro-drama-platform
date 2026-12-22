from rain_shoot import *
def fetch(n):
 key='ep1_s1_'+n
 row=read(shoot.ledger(key))
 if row['status']=='stored':return
 dst=out/'staging'/key/'service'
 state=shot_take.query(ep,row['sid'],dst)
 print(stamp(),n,state.get('gen_status'),list(state)[:15],[(f.name,f.stat().st_size)for f in dst.glob('*')],flush=True)
 if state.get('gen_status')=='unparsed':print(str(state.get('raw','')).split('http')[0][-145:])
 if read(shoot.ledger(key))['status']=='stored':return
 files=[f for f in dst.rglob('*.mp4')if not shot_take.media_problem(f,shoot.scope['packs'][key]['duration'])]
 if len(files)!=1:return
 f=files[0];sid=row['sid']
 receipt=read(shot_take.pending_file(ep,key,sid,'final'))
 assert receipt['manifest']['prompt_sha256']==row['prompt']
 existing=[t.parent for t in (pack(key).parent/'renders').glob('*/generation.json') if read(t)['submit_id']==sid]
 if read(shoot.ledger(key))['status']=='stored':return
 folder=existing[0]if existing else shot_take.make_take(ep,key,sid,f,row['credits'],'seedance2.5',(receipt['prompt'],receipt['manifest']),meta=receipt['meta'])
 movie=folder/read(folder/'generation.json')['video']
 assert sha(movie)==sha(f)
 row.update(status='stored',path=rel(movie),streams=probe(movie)['streams'],sha=sha(f),saved=stamp(),remote='success',method='query_result_download')
 save(shoot.ledger(key),row)
 print(stamp(),key,'retrieved')
if __name__=='__main__':
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(2)as pool:list(pool.map(fetch,sys.argv[1:]))

