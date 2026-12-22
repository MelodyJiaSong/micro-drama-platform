from common_s import *
m=read(work/'models.json')
print(m['default_video_model'])
print(str(next(x for x in m['models'] if x['id']=='jimeng_video'))[:1720])
print('log',RequestLog(ep).__dict__)
for f in [prev,ep/'previews/ep01_edit_720_v1',ep/'previews/ep01_seedance_720_v1']:
 print(f.name,[(t.name,t.stat().st_size) for t in (f/'_internal').iterdir() if t.is_file()][:19])
print('receipt folder',(ep/'_internal/request_log.md').stat().st_size)
p=(ep/'_internal/request_log.md').read_text('utf8')
print(p[-680:])
print({k:[(r['key'],r['upload']) for r in read(pack(k)/'manifest.json')['refs']] for k in [groups[-1]]})
