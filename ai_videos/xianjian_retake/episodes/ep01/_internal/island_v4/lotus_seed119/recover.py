from voice import *
import time
rid=read(H/'request.json')['request_id']
for t in range(18):
 print(time.strftime('%H:%M:%S'),flush=True)
 if (H/'pickup').exists() and any((H/'pickup').glob('*')):break
 if fetch('pickup',rid):break
 if read(H/'pickupstate.json')['state']not in ('queued','pending','running'):break
 time.sleep(25)
