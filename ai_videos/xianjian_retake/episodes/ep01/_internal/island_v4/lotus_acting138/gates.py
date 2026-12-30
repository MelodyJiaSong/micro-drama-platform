from inventory import *
m=p/'ep03_lotus_take138'
zz=read(m/'preview.json')
evidence=dict(sha=zz['sha256'],checks=[])
for flags in ([],['--boards'],['--for-generation'],['--boards','--for-generation']):
 a=sp.run([sys.executable,'tools/preview_handoff.py',str(m),*flags],capture_output=True,encoding='utf8',errors='replace')
 item=dict(args=flags,rc=a.returncode,output=a.stdout.strip()+a.stderr.strip())
 evidence['checks'].append(item)
 print(flags,a.returncode,item['output'][:91],flush=True)
write(u/'gates.json',evidence)
assert all(r['rc']!=0 for r in evidence['checks'])
reg=read(e/'_internal/reference_use.json')
assert all(x in reg['review']and x not in reg['allowed']for x in read(u/'delivery.json')['manuallyReviewedBlocking'])
print('10 specifically inspected grey models blocked')
