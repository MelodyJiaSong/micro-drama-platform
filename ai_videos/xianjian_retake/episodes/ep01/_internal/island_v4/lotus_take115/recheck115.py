from gate115 import *
before=W/'first-bind.json'
prior=W/'ready.json'
if not before.exists():
 assert sha(prior)==sha(F)
 shutil.copyfile(prior,before)
b=read(before);inputs=b['inputs']
assert all(Path(k).is_file()and sha(k)==v for k,v in inputs.items())
for item in b['items'].values():
 assert all(sha(k)==v for k,v in item['evidence'].items())
a=C.snapshot(D);old=b['source_snapshot'];diff={k:[old.get(k),a.get(k)] for k in set(old)|set(a) if old.get(k)!=a.get(k)}
assert diff==read(W/'diff.json')and list(diff)==[rel(E/'previews/ep01_inn052/README.md')],list(diff)[:4]
assert sha(prior)==sha(F) and read(W/'scope.json')['hash']==sha(plan)
proof=W/'recheck.json'
save(proof,dict(at=now(),changes=diff,unchanged=len(inputs),reason='另一会话新增第一集客栈门口机位审看说明。第三集荷叶水阵全部输入、实际回执、故事和审稿证据未变。保留原记录，仅继续最后一个素材入库失败且复查失败的镜头。'))
prior.rename(W/'prior-ready.json')
verify()