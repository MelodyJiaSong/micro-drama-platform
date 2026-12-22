from ingest7 import *
def loop():
 start=time.monotonic()
 while time.monotonic()-start<1800:
  states={k:read(cash(k))['status']if cash(k).exists()else 'waiting'for k in keys}
  for key in keys:
   if states[key]=='stored'and not(cut/(key+'.json')).exists():scan(key)
  jobs=[k for k in keys if states[k]=='stored'and not(cut/(k+'_words.json')).exists()]
  finished=all(s in ['stored','failed','check'] for s in states.values())
  if jobs and (len(jobs)>=5 or finished):
   label='hear_'+hashlib.sha256(str(jobs).encode()).hexdigest()[:9];print(stamp(),label,flush=True)
   if not (cut/(label+'_start.json')).exists():save(cut/(label+'_start.json'),dict(keys=jobs));hear(jobs,label)
  if finished:break
  time.sleep(15)
if __name__=='__main__':loop()
