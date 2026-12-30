from diff53 import *
assert list(ch)==[rel(E/'previews/ep03_lotus_space116/README.md')]
assert sha(F)==sha(W/'ready.json')
j=W/'recheck.json'
save(j,dict(at=now(),reason='第三集荷叶水阵机位审看 116 新增说明文件。第一集所有输入与审查证据逐个复核无变化。仅用于回片审看及本地试剪，不追加付费生成。',prior=sha(F),unchanged=len(r['inputs']),diff=ch))
shutil.copy2(F,W/'initial-ready.json')
C.bind(D,[*r['inputs'],rel(j)])
for key,row in r['items'].items():
 assert read(F)['inputs'].get(rel(j))==sha(j)
 C.complete(D,key,[*row['evidence'],rel(j)],row['by'],row['note'])
 print(key,now(),flush=True)
C.gate(E)
shutil.copy2(F,W/'ready.json')
