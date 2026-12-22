from shoot import *
key='ep1_s1_g5'
row=read(ledger(key))
if row['status']=='stored':quit()
assert row['remote']=='success'
sid=row['sid']
result=shot_take.query(ep,sid,None)
assert result['gen_status']=='success'
print(stamp(),'refreshed',flush=True)
url=video_url(result)
dst=work/'staging'/key/'new_url.mp4'
if not dst.exists() and read(ledger(key))['status']!='stored':
 RequestLog(ep).download('dreamina',url,dst,timeout=180,attempt=3)
if dst.exists():
 problem=shot_take.media_problem(dst,19)
 print(stamp(),dst.stat().st_size,problem,flush=True)
 if not problem:
  save(dst.with_suffix('.json'),dict(submit_id=sid,source=rel(dst),sha=sha(dst),duration=19))

