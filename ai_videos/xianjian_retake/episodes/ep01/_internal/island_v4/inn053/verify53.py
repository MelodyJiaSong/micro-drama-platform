from base53 import *
from copy import deepcopy
q=deepcopy(P);q['seedance']['groups']=deepcopy(groups)
for g in q['seedance']['groups']:
 x=Path(g['inputs'][0]['path']).parent.parent/'prompt053.txt'
 if not x.exists():x.write_bytes(joined(g).encode())
 assert x.read_bytes()==joined(g).encode()
 g.update(promptPath=rel(x),promptSha256=sha(x))
q.update(tagline='EP1 酒剑仙补拍 · 原片摘段 95.92 秒，逐镜独立生成 131 秒。静图为位置参考。')
dest=E/'previews/ep01_inn053_inputs';dest.mkdir(exist_ok=True);save(dest/'audio_preview.json',q)
if not (W/'review.json').exists():
 assert 'blockers: []'in (ad/'final.md').read_text('utf-8-sig')
 save(W/'review.json',{'pass':True,'reviewer':'/root/firstlook','manifest':sha(A),'sha':sha(ad/'final.md'),'conclusion':'通过故事及拍摄准备审阅。保留中间客房段，靴尖和收脚、开盖递回已补在拍摄稿，待验实际拍摄效果。'})
 event(T/'events.jsonl',event='worker.completed',worker_id='firstlook',report=sha(ad/'final.md'))
