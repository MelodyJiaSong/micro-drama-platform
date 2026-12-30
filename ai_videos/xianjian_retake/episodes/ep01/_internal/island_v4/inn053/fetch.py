from gate53 import *
def fetch(k):
 d=W/k;rec=read(d/'receipt.json');sid=rec['submit_id']
 if (d/'video.json').exists():return
 assert read(d/'status.json')['status']=='success'
 x=shot_take.query(E,sid,None)
 assert x['gen_status']=='success' and video_url(x)
 if (d/'video.json').exists():return
 p=d/'fetch2.mp4';out=d/'original.mp4';dur=read(d/'manifest.json')['seconds']
 log.download('dreamina',video_url(x),p,timeout=200,attempt=2)
 assert not shot_take.media_problem(p,dur)
 if not out.exists():p.rename(out)
 else:assert sha(out)==sha(p)
 if not (d/'video.json').exists():save(d/'video.json',dict(at=now(),sid=sid,sha=sha(out),file=rel(out),credits=rec.get('credit_count'),probe=probe(out)))
 print(now(),k,sha(out),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(2)as pool:list(pool.map(fetch,['B20','B27']))
