from voice import *
v=log('GET /v1/models',{},lambda:c.request('GET','/v1/models'));print(v['default_voice_model'])
save('models',v)
print([k for k in v if 'audio'in k or 'voice'in k or 'asr'in k])
for kv in v.get('models',[]):
 if v['default_voice_model'] in str(kv):print(str(kv)[:550])