from common_s import *
import collections
data=(ep/'_internal/request_log.md').read_text('utf8')
for item in re.findall(r'\x60\x60\x60json\s*(\{.*?\})\s*\x60\x60\x60',data[-500000:],re.S)[-85:]:
 try:r=json.loads(item)
 except:continue
 s=str(r)
 if 'e049a858' in s or 'download' in r.get('operation','').lower():
    print([(k,str(v)[:96])for k,v in r.items()if k in ('operation','event','time','ts','error','phase')],list(r)[:3],len(s))
print([str(t.relative_to(work)) for t in (work/'staging').rglob('*')][:15])
