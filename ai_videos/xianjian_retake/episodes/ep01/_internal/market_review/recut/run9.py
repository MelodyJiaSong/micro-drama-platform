from picture9 import *
import mix9
q=layout()
save(rd/'edit.json',q)
print('edl',q['frames'],len(q['clips']),len(q['items']),len(q['cues']),flush=True)
with ThreadPoolExecutor(2) as pool:
 f=pool.submit(render,q);mix9.run(q);f.result()
print('render ready',flush=True)
