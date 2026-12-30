from units import *
def watch():
 while True:
  current=status()
  pending=[k for k,st in current['byid'].items() if st=='downloaded' and not (W/k/'review-meta.json').exists()]
  if pending:
   result=sp.run([sys.executable,str(W/'compare.py')],timeout=480)
   if result.returncode:print('failed comparison',pending,flush=True)
  if current['stopped'] and not pending and not set(current['byid'].values())-{'downloaded','fail','failed','transfer_error','canceled','cancelled'}:return
  if len(current['byid'])==72 and not set(current['byid'].values())-{'downloaded','failed','fail','transfer_error','canceled','cancelled'}:return
  if (W/'progress.json').stat().st_mtime < time.time()-2400:return
  time.sleep(35)
if __name__=='__main__':watch()
