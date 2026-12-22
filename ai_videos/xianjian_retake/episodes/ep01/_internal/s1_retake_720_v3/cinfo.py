from common_s import *
m=read(work/'models.json')
print(list(m))
for r in m['models']:print(r['id'],r['available'],r.get('modes'),r.get('name',''))
c=read(old/'confirmation.json')
for k in ['media_source','review','voice_samples','render_options','current_cut']:print(k,str(c[k])[:355])
print('old',list(read(old/'models.json')))
for rec in (ep/'_internal/request_log.md').read_text('utf8').splitlines()[::-1]:
 if 'request_id' in rec and 'options' in rec and ('dreamina' in rec or 'multimodal' in rec):
    i=rec.find('options')
    print(rec[:160],rec[i-15:i+439]);break
