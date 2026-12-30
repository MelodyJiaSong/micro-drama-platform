from base53 import *
a=read(W/'delivery.json')
for f,k in [('ep01_inn053_cut-played.json','episode'),('raw-final.json','raw')]:
 t=read(W/f);assert t['sha']==a[k] and not t['missed']
assert sha(W/'ep1-selected.mp4')==a['episode']and sha(W/'rushes.mp4')==a['raw']
assert sha(F)==sha(W/'ready.json')
event(T/'events.jsonl',event='pipeline.completed',status='internal-review',episode=a['episode'],rushes=a['raw'])
event(T.parent/'index.jsonl',status='completed')
print('verified',a['episode'][:12],a['raw'][:12],a['creditsFromSuccessReceipts'])
